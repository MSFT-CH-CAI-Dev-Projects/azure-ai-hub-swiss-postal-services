"""Stage the same committed build inputs for local Docker, CI and ACR."""

import io
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND = "src/backends/hub"
FRONTEND = "src/frontends/hub"


def _export(tree: str, destination: Path, *paths: str) -> None:
    data = subprocess.check_output(["git", "archive", tree, "--", *paths], cwd=ROOT)
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        archive.extractall(destination, filter="data")


def stage_image(destination: Path) -> str:
    revision = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()
    if subprocess.check_output(
        ["git", "status", "--porcelain", "--", BACKEND, FRONTEND], cwd=ROOT
    ):
        raise ValueError("Build only a clean, reviewed frontend and backend revision")

    destination.mkdir()
    _export(
        f"{revision}:{BACKEND}",
        destination,
        "Dockerfile",
        ".dockerignore",
        "pyproject.toml",
        "uv.lock",
        "src/postal_hub/*.py",
        "src/postal_hub/releases.json",
    )
    _export(
        f"{revision}:{FRONTEND}",
        destination / "frontend",
        "package.json",
        "package-lock.json",
        "index.html",
        "tsconfig.json",
        "vite.config.ts",
        "src/*.ts",
        "src/*.tsx",
        "src/*.css",
        "src/assets/*.jpg",
    )
    return revision


if __name__ == "__main__":
    stage_image(Path(sys.argv[1]))
