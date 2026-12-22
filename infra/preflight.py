"""Reject unsafe azd inputs and ARM previews without printing operator values."""

import json
import os
import re
import subprocess
from collections.abc import Mapping
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

INFRA = Path(__file__).resolve().parent


def approved_location() -> str:
    profile = (INFRA.parent / "docs/hub-profile.md").read_text()
    match = re.search(
        r"^\| Preferred Azure location \| ([A-Za-z ]+) for ", profile, re.MULTILINE
    )
    if not match:
        raise ValueError("No approved Azure location in hub profile")
    return match[1].lower().replace(" ", "")


def validate(env: Mapping[str, str]) -> str:
    name = env.get("AZURE_ENV_NAME", "")
    if not re.fullmatch(r"[a-z][a-z0-9-]{1,22}[a-z0-9]", name):
        raise ValueError("Expected a lowercase, 3-24 character environment name")
    group = f"rg-post-hub-{name}"
    if env.get("AZURE_RESOURCE_GROUP", group) != group:
        raise ValueError("Resource group must match rg-post-hub-<environment>")
    if env.get("AZURE_LOCATION") != approved_location():
        raise ValueError("Unapproved Azure location")
    if not re.fullmatch("[1-9][0-9]{0,8}", env.get("HUB_MONTHLY_BUDGET", "")):
        raise ValueError("Set the approved monthly budget in whole billing units")
    start = env.get("HUB_BUDGET_START", "")
    if not re.fullmatch(r"\d{4}-\d{2}-01T00:00:00Z", start):
        raise ValueError("Expected a UTC budget month start")
    try:
        date.fromisoformat(start[:10])
    except ValueError:
        raise ValueError("Invalid budget month") from None
    for key in ("HUB_ALERTS_RESOURCE_GROUP", "HUB_ALERTS_NAME"):
        if not re.fullmatch(r"[a-zA-Z0-9_.-]+", env.get(key, "")):
            raise ValueError("Configure the existing budget notification action group")
    phase = env.get("HUB_PHASE")
    if phase not in ("bootstrap", "stage", "release"):
        raise ValueError("Select bootstrap, stage or release")
    digest = env.get("HUB_IMAGE_DIGEST", "")
    if phase == "bootstrap":
        if digest != "none":
            raise ValueError("Set HUB_IMAGE_DIGEST to none for bootstrap")
    elif not re.fullmatch("sha256:[0-9a-f]{64}", digest):
        raise ValueError("Provide the immutable image digest, not a tag")
    return group


def check_preview(preview: object, group: str) -> None:
    if not isinstance(preview, dict) or preview.get("error"):
        raise ValueError("Failed ARM preview")
    changes = preview.get("changes")
    if not isinstance(changes, list) or not changes:
        raise ValueError("Missing ARM changes")
    location = approved_location()
    found = False
    for change in changes:
        if not isinstance(change, dict) or not isinstance(
            change.get("resourceId"), str
        ):
            raise TypeError("Invalid ARM change")
        if change.get("changeType") not in {"Create", "NoChange", "Modify", "Deploy"}:
            raise ValueError("Incomplete or destructive preview; review privately")
        match = re.search(
            r"/resourceGroups/([^/]+)", change["resourceId"], re.IGNORECASE
        )
        if match:
            if match[1] != group:
                raise ValueError("Unexpected resource group in ARM preview")
            found = True
        after = change.get("after") or {}
        if not isinstance(after, dict) or after.get("location", location) != location:
            raise ValueError("Unexpected location in ARM preview")
        properties = after.get("properties") or {}
        platform = properties.get("infrastructureResourceGroup")
        if "infrastructureResourceGroup" in properties and not re.fullmatch(
            f"{group}-platform-[a-z0-9]{{13}}", platform or ""
        ):
            raise ValueError("Unexpected managed infrastructure group")
    if not found:
        raise ValueError("Expected group not present in ARM preview")


def run_json(*args: str) -> object:
    result = subprocess.run(args, capture_output=True, check=True)
    return json.loads(result.stdout)


def check_context(env: Mapping[str, str]) -> str:
    group = validate(env)
    if env.get("HUB_APPROVED_ENV") != env["AZURE_ENV_NAME"]:
        raise ValueError("Operator approval required for this environment")
    context = run_json(
        "az", "account", "show", "--query", "[id,tenantId]", "-o", "json"
    )
    if context != [env["AZURE_SUBSCRIPTION_ID"], env["AZURE_TENANT_ID"]]:
        raise ValueError("Azure CLI context does not match azd")
    return group


def preflight(env: Mapping[str, str]) -> None:
    group = check_context(env)
    parameters = json.loads((INFRA / "main.parameters.json").read_text())["parameters"]
    values = {
        name: {"value": env[entry["value"][2:-1]]} for name, entry in parameters.items()
    }
    with TemporaryDirectory() as tmp:
        template = Path(tmp) / "main.json"
        subprocess.run(
            ["bicep", "build", str(INFRA / "main.bicep"), "--outfile", str(template)],
            check=True,
            capture_output=True,
        )
        preview = run_json(
            "az",
            "deployment",
            "sub",
            "what-if",
            "--location",
            env["AZURE_LOCATION"],
            "--template-file",
            str(template),
            "--parameters",
            json.dumps(values),
            "--no-pretty-print",
            "--output",
            "json",
        )
    check_preview(preview, group)


if __name__ == "__main__":
    try:
        preflight(os.environ)
    except (
        OSError,
        subprocess.CalledProcessError,
        json.JSONDecodeError,
        KeyError,
        TypeError,
    ):
        raise SystemExit(
            "Provisioning blocked: check CLI context, inputs, compiler and ARM preview"
        ) from None
    except ValueError as error:
        raise SystemExit(str(error)) from None
    print("Approved environment, location and resource group preview matched.")
