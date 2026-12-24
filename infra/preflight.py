"""Reject unsafe azd inputs and ARM previews without printing operator values."""

import json
import os
import re
import subprocess
from collections.abc import Mapping
from datetime import UTC, date, datetime
from ipaddress import IPv4Address
from pathlib import Path
from tempfile import TemporaryDirectory

import uc004_hosted as hosted
import uc004_trial as trial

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
    if phase not in ("bootstrap", "stage", "release", trial.PHASE):
        raise ValueError("Select a supported hub phase")
    digest = env.get("HUB_IMAGE_DIGEST", "")
    if phase in ("bootstrap", trial.PHASE):
        if digest != "none":
            raise ValueError(
                "Set HUB_IMAGE_DIGEST to none when deploying without a host"
            )
    elif not re.fullmatch("sha256:[0-9a-f]{64}", digest):
        raise ValueError("Provide the immutable image digest, not a tag")
    if phase == trial.PHASE:
        if env.get("HUB_TRIAL_APPROVAL") != "uc-004-swiss-standard":
            raise ValueError("Separate approval required for the Swiss-only trial")
        if env["HUB_MONTHLY_BUDGET"] != "1" or start != datetime.now(UTC).strftime(
            "%Y-%m-01T00:00:00Z"
        ):
            raise ValueError("Expected a one-unit trial budget for the current month")
        if not re.fullmatch(trial.GUID, env.get("HUB_TRIAL_PRINCIPAL_ID", "")):
            raise ValueError("Expected the approved trial developer")
        try:
            address = IPv4Address(env.get("HUB_TRIAL_CLIENT_IPV4", ""))
        except ValueError:
            raise ValueError("Invalid trial IPv4 address") from None
        if not address.is_global or address.is_multicast:
            raise ValueError("Only one public IPv4 address is allowed")
    elif any(v for k, v in env.items() if k.startswith("HUB_TRIAL_")):
        raise ValueError("Do not use trial settings in a hub deployment")
    ai = env.get("HUB_UC004_AI", "")
    if ai not in ("", hosted.OPTION) or (ai and phase == trial.PHASE):
        raise ValueError("Use HUB_UC004_AI=hosted only for a hub deployment")
    if (
        ai
        and phase == "release"
        and not re.fullmatch(trial.GUID, env.get("HUB_HOST_PRINCIPAL_ID", ""))
    ):
        raise ValueError("Stage the app before releasing hosted AI access")
    return group


# What-if can't preview Microsoft Graph objects; bootstrap verifies them live instead.
GRAPH_WARNINGS = [
    {"code": "ExtensibleResourceNotSupported", "level": "Warning", "target": target}
    for target in ("registration", "principal")
]


def check_preview(preview: object, group: str) -> None:
    if (
        not isinstance(preview, dict)
        or preview.get("status") != "Succeeded"
        or preview.get("error")
        or preview.get("potentialChanges")
        or not isinstance(preview.get("diagnostics") or [], list)
        or any(
            not isinstance(d, dict)
            or {k: d.get(k) for k in ("code", "level", "target")} not in GRAPH_WARNINGS
            for d in preview.get("diagnostics") or []
        )
    ):
        raise ValueError("Failed or incomplete ARM preview")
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


def run_json(*args: str, stdin: bytes | None = None) -> object:
    result = subprocess.run(args, input=stdin, capture_output=True, check=True)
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
    if env["HUB_PHASE"] == trial.PHASE:
        user = run_json(
            "az", "ad", "signed-in-user", "show", "--query", "id", "-o", "json"
        )
        if user != env["HUB_TRIAL_PRINCIPAL_ID"]:
            raise ValueError("The signed-in user is not the approved trial developer")
        if run_json("az", "group", "exists", "-n", group, "-o", "json") is not False:
            raise ValueError("The trial requires a new resource group")
        alerts = run_json(
            "az",
            "monitor",
            "action-group",
            "show",
            "-g",
            env["HUB_ALERTS_RESOURCE_GROUP"],
            "-n",
            env["HUB_ALERTS_NAME"],
            "--query",
            "enabled && length(emailReceivers[?status=='Enabled']) > `0`",
            "-o",
            "json",
        )
        if alerts is not True:
            raise ValueError("The existing email alert destination is not enabled")
    elif env.get("HUB_UC004_AI") and env["HUB_PHASE"] == "release":
        identities = run_json(
            "az",
            "resource",
            "list",
            "-g",
            group,
            "--resource-type",
            "Microsoft.App/containerApps",
            "--query",
            "[].identity.principalId",
            "-o",
            "json",
        )
        if identities != [env["HUB_HOST_PRINCIPAL_ID"]]:
            raise ValueError("Grant AI access only to the staged app's own identity")
    return group


def preview_deployment(env: Mapping[str, str]) -> dict:
    parameters = json.loads((INFRA / "main.parameters.json").read_text())["parameters"]
    values = {
        name: {"value": env[key]}
        for name, entry in parameters.items()
        if (key := entry["value"][2:-1]) in env
    }
    with TemporaryDirectory() as tmp:
        template = Path(tmp) / "main.json"
        subprocess.run(
            ["bicep", "build", str(INFRA / "main.bicep"), "--outfile", str(template)],
            check=True,
            capture_output=True,
        )
        return run_json(
            "az",
            "deployment",
            "sub",
            "what-if",
            "--location",
            env["AZURE_LOCATION"],
            "--template-file",
            str(template),
            "--parameters",
            "@-",
            "--no-prompt",
            "true",
            "--no-pretty-print",
            "--output",
            "json",
            stdin=json.dumps(values).encode(),
        )


def preflight(env: Mapping[str, str]) -> None:
    group = check_context(env)
    is_trial = env["HUB_PHASE"] == trial.PHASE
    if is_trial:
        trial.check_prices_and_capacity(env, run_json)
    preview = preview_deployment(env)
    check_preview(preview, group)
    if is_trial:
        trial.check_preview(preview, env, group)
        return
    for change in preview["changes"]:
        resource = change["resourceId"].lower()
        if "/providers/microsoft.insights/diagnosticsettings/" in resource:
            raise ValueError("Unexpected diagnostic export in the hub preview")
        if hosted.is_ai_change(resource) and not env.get("HUB_UC004_AI"):
            raise ValueError("Unexpected service or access in the hub preview")
    if env.get("HUB_UC004_AI"):
        hosted.check_preview(preview, env, group)


if __name__ == "__main__":
    try:
        preflight(os.environ)
    except (
        OSError,
        ArithmeticError,
        AttributeError,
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
