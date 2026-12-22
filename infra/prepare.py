"""Private operator step between bootstrap and staging. No access from CI."""

import argparse
import logging
import os
import re
import shutil
import subprocess
from collections.abc import Mapping
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID

import requests
from azure.core.exceptions import AzureError
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

from preflight import INFRA, check_context, run_json

SECRET = "entra-sign-in"


def ensure_credential(
    graph: requests.Session,
    vault: SecretClient,
    application: str,
    expected_name: str,
    days: int,
    rotate: bool,
) -> None:
    response = graph.get(
        application,
        params={"$select": "uniqueName,passwordCredentials"},
        timeout=30,
    )
    response.raise_for_status()
    metadata = response.json()
    if metadata.get("uniqueName") != expected_name:
        raise ValueError("Registration does not belong to this environment")
    keys = {
        item["keyId"]: item["endDateTime"]
        for item in metadata["passwordCredentials"]
        if item.get("displayName") == SECRET
    }
    existing = next(
        (item for item in vault.list_properties_of_secrets() if item.name == SECRET),
        None,
    )
    now = datetime.now(UTC)
    if existing is not None:
        key = (existing.tags or {}).get("keyId")
        if key not in keys or not existing.enabled:
            raise ValueError("Vault and directory disagree; reconcile privately")
        if not rotate:
            if datetime.fromisoformat(keys[key]) <= now:
                raise ValueError("Credential expired; approved rotation required")
            return
    elif keys or rotate:
        raise ValueError("Missing vault entry; reconcile before retrying")
    if len(keys) > 1:
        raise ValueError("Verify rotation and retire the previous credential first")

    expiry = now + timedelta(days=days)
    created = graph.post(
        f"{application}/addPassword",
        json={
            "passwordCredential": {
                "displayName": SECRET,
                "endDateTime": expiry.isoformat(),
            }
        },
        timeout=30,
    )
    created.raise_for_status()
    password = created.json()
    vault.set_secret(
        SECRET,
        password["secretText"],
        tags={"keyId": password["keyId"]},
        expires_on=expiry,
    )


def publish(registry: str) -> str:
    source = INFRA.parent / "src/backends/hub"
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    if subprocess.check_output(["git", "status", "--porcelain", "--", str(source)]):
        raise ValueError("Publish only a clean, reviewed backend revision")
    image = f"hub:{revision}"
    with TemporaryDirectory() as tmp:
        build = Path(tmp)
        for name in ("Dockerfile", ".dockerignore", "pyproject.toml", "uv.lock"):
            shutil.copyfile(source / name, build / name)
        package = Path("src/postal_hub")
        (build / package).mkdir(parents=True)
        files = subprocess.check_output(
            [
                "git",
                "ls-files",
                "--",
                "src/postal_hub/*.py",
                "src/postal_hub/releases.json",
            ],
            cwd=source,
            text=True,
        )
        for filename in files.splitlines():
            shutil.copyfile(source / filename, build / filename)
        subprocess.run(
            [
                "az",
                "acr",
                "build",
                "-r",
                registry,
                "-t",
                image,
                "--no-logs",
                str(build),
            ],
            check=True,
            capture_output=True,
        )
    digest = run_json(
        "az",
        "acr",
        "manifest",
        "show-metadata",
        "-r",
        registry,
        "-n",
        image,
        "--query",
        "digest",
        "-o",
        "json",
    )
    if not isinstance(digest, str) or not re.fullmatch("sha256:[0-9a-f]{64}", digest):
        raise ValueError("Registry did not return a release digest")
    return digest


def prepare(env: Mapping[str, str], rotate: bool) -> None:
    group = check_context(env)
    if not rotate and env["HUB_PHASE"] != "bootstrap":
        raise ValueError("Build after bootstrap, before staging")
    name = env["HUB_VAULT_NAME"]
    if not re.fullmatch(r"kv-[a-z0-9]{13}", name):
        raise ValueError("Expected a bootstrapped vault")
    token = name[3:]
    registry = f"hub{token}"
    if (
        not env["HUB_REGISTRY"].startswith(f"{registry}.")
        or run_json(
            "az",
            "keyvault",
            "show",
            "-g",
            group,
            "-n",
            name,
            "--query",
            'tags."azd-env-name"',
            "-o",
            "json",
        )
        != env["AZURE_ENV_NAME"]
    ):
        raise ValueError("Bootstrap outputs do not match this environment")
    days = int(env["HUB_CREDENTIAL_DAYS"])
    if not 1 <= days <= 365:
        raise ValueError("Set an approved expiration from 1 to 365 days")
    client_id = UUID(env["HUB_CLIENT_ID"])
    application = f"https://graph.microsoft.com/v1.0/applications(appId='{client_id}')"
    os.environ["AZURE_TOKEN_CREDENTIALS"] = "AzureCliCredential"
    with (
        DefaultAzureCredential(require_envvar=True) as credential,
        requests.Session() as graph,
    ):
        graph.headers["Authorization"] = (
            "Bearer "
            + credential.get_token("https://graph.microsoft.com/.default").token
        )
        with SecretClient(f"https://{name}.vault.azure.net", credential) as vault:
            ensure_credential(graph, vault, application, f"hub-{token}", days, rotate)
    if not rotate:
        print(f"HUB_IMAGE_DIGEST={publish(registry)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--rotate", action="store_true", help="Create one overlapping version only"
    )
    args = parser.parse_args()
    logging.disable(logging.CRITICAL)
    try:
        prepare(os.environ, args.rotate)
    except (
        OSError,
        ValueError,
        KeyError,
        subprocess.CalledProcessError,
        AzureError,
        requests.RequestException,
    ):
        raise SystemExit(
            "Preparation stopped. Check approvals, bootstrap outputs, access, "
            "credential metadata and registry build privately before retrying."
        ) from None
