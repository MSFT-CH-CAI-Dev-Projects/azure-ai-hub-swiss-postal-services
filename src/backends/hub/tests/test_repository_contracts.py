import re
from pathlib import Path

from postal_hub.catalog import Perspective, released_catalog

ROOT = Path(__file__).resolve().parents[4]
SPECS = ROOT / "use-cases"
WORKSHOPS = ROOT / "workshops"
SPEC_LINK = re.compile(r"\[(UC-\d{3})\]\(([^)]+\.md)\)")


def test_catalog_links_match_spec_ids_and_statuses() -> None:
    catalog = (SPECS / "README.md").read_text()
    entries = re.findall(
        r"^\| (UC-\d{3}) \| \[([^\]]+)\]\(([^)]+)\) \| .+ \| (\w+) \|$",
        catalog,
        re.MULTILINE,
    )
    assert sorted(row[2] for row in entries) == sorted(
        spec.name for spec in SPECS.glob("uc-*.md")
    )
    for identifier, title, filename, status in entries:
        spec = (SPECS / filename).read_text()
        assert filename.startswith(f"{identifier.lower()}-")
        assert spec.startswith(f"# {identifier}: {title}\n")
        assert f"**Status:** {status}\n" in spec


def test_releases_match_implemented_specs() -> None:
    lines = (SPECS / "README.md").read_text().splitlines()
    implemented = {
        line.split("|")[1].strip().lower()
        for line in lines
        if line.startswith("| UC-") and line.endswith("| Implemented |")
    }
    assert {demo.id for demo in released_catalog().demos} == implemented


def workshop_mappings(page: Path) -> list[tuple[str, str, str]]:
    mappings = []
    for line in page.read_text().splitlines():
        row = re.match(r"^\| (\d+) ", line)
        for identifier, target in SPEC_LINK.findall(line):
            mappings.append((row[1] if row else "", identifier, target))
    return sorted(mappings)


def test_workshop_translations_link_the_same_specs() -> None:
    for english in WORKSHOPS.rglob("*.md"):
        if english.name.endswith(".de.md"):
            assert english.with_name(
                english.name.removesuffix(".de.md") + ".md"
            ).is_file()
            continue
        german = english.with_suffix(".de.md")
        links = workshop_mappings(english)
        assert links == workshop_mappings(german), english
        for _, identifier, target in links:
            spec = (english.parent / target).resolve()
            assert spec.parent == SPECS and spec.is_file(), spec
            assert spec.name.startswith(f"{identifier.lower()}-")


def test_profile_perspectives_and_translations_match_contract() -> None:
    profile = (ROOT / "docs/hub-profile.md").read_text()
    section = profile.split("## Perspectives\n")[1].split("\n## ")[0]
    ids = re.findall(r"^\| `([^`]+)` \|", section, re.MULTILINE)
    assert set(ids) == set(Perspective)
    for language in ("German", "French", "Italian", "English"):
        row = next(
            line for line in section.splitlines() if line.startswith(f"| {language} |")
        )
        labels = row.strip("|").split("|")[1:]
        assert len(labels) == len(ids) and all(label.strip() for label in labels)
