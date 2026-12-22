import pytest
from pydantic import ValidationError

from postal_hub.catalog import Catalog, Demo, Perspective


def entry(identifier: str, route: str) -> Demo:
    return Demo(
        id=identifier,
        titleKey=f"{identifier}.title",
        route=route,
        perspectives=[Perspective.service],
    )


@pytest.mark.parametrize(
    "route", ["//example.org", "/../outside", "https://example.org"]
)
def test_manifest_only_allows_local_demo_paths(route: str) -> None:
    with pytest.raises(ValidationError, match="route"):
        entry("uc-901", route)


@pytest.mark.parametrize(
    ("identifier", "route", "message"),
    [
        ("uc-901", "/second", "Duplicate demo ID"),
        ("uc-902", "/first", "Duplicate demo route"),
    ],
)
def test_ambiguous_catalog_entries_are_rejected(
    identifier: str, route: str, message: str
) -> None:
    with pytest.raises(ValidationError, match=message):
        Catalog(demos=[entry("uc-901", "/first"), entry(identifier, route)])
