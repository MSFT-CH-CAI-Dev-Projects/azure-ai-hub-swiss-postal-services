"""Stage the same committed build inputs for local Docker, CI and ACR."""

import io
import json
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND = "src/backends/hub"
FRONTEND = "src/frontends/hub"
UC004_INPUTS = "data/synthetic/uc-004/inputs"


def _export(tree: str, destination: Path, *paths: str) -> None:
    data = subprocess.check_output(["git", "archive", tree, "--", *paths], cwd=ROOT)
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        archive.extractall(destination, filter="data")


def stage_image(destination: Path) -> str:
    revision = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()
    if subprocess.check_output(
        ["git", "status", "--porcelain", "--", BACKEND, FRONTEND, UC004_INPUTS],
        cwd=ROOT,
    ):
        raise ValueError("Build only a clean, reviewed application and input revision")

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
    inputs = destination / "uc004_inputs"
    _export(f"{revision}:{UC004_INPUTS}", inputs, "manifest.json", "[A-G]-[DF][12].png")
    if any(p.is_symlink() or not p.is_file() for p in inputs.iterdir()):
        raise ValueError("UC-004 inputs must be regular files")
    cases = json.loads((inputs / "manifest.json").read_bytes())["cases"]
    images = {image for case in cases.values() for image in case["pages"].values()}
    if {p.name for p in inputs.iterdir()} != images | {"manifest.json"}:
        raise ValueError("UC-004 pages do not match the input manifest")
    return revision


if __name__ == "__main__":
    stage_image(Path(sys.argv[1]))
