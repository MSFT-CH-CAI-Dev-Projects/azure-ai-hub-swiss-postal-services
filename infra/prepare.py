"""Private operator step between bootstrap and staging. No access from CI."""

import logging
import os
import re
import shutil
import subprocess
from collections.abc import Mapping
from pathlib import Path
from tempfile import TemporaryDirectory

from preflight import INFRA, check_context, run_json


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


def prepare(env: Mapping[str, str]) -> None:
    group = check_context(env)
    if env["HUB_PHASE"] != "bootstrap":
        raise ValueError("Build after bootstrap, before staging")
    server = env["HUB_REGISTRY"]
    registry = server.split(".")[0]
    if not re.fullmatch(r"hub[a-z0-9]{13}", registry) or not server.startswith(
        f"{registry}."
    ):
        raise ValueError("Expected a bootstrapped registry")
    tag = run_json(
        "az",
        "acr",
        "show",
        "-g",
        group,
        "-n",
        registry,
        "--query",
        'tags."azd-env-name"',
        "-o",
        "json",
    )
    if tag != env["AZURE_ENV_NAME"]:
        raise ValueError("Bootstrap outputs do not match this environment")
    print(f"HUB_IMAGE_DIGEST={publish(registry)}")


if __name__ == "__main__":
    logging.disable(logging.CRITICAL)
    try:
        prepare(os.environ)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError):
        raise SystemExit(
            "Preparation stopped. Check approvals, bootstrap outputs, access "
            "and the registry build privately before retrying."
        ) from None
