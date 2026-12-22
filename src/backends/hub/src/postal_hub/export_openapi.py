"""Export the shared schemas at build time without starting a web server."""

from fastapi.openapi.models import OpenAPI

from postal_hub.catalog import Catalog


def schema() -> OpenAPI:
    catalog = Catalog.model_json_schema(ref_template="#/components/schemas/{model}")
    components = catalog.pop("$defs")
    components["Catalog"] = catalog
    return OpenAPI.model_validate(
        {
            "openapi": "3.1.0",
            "info": {"title": "Postal demo hub", "version": "0.1.0"},
            "paths": {},
            "components": {"schemas": components},
        }
    )


if __name__ == "__main__":
    print(schema().model_dump_json(by_alias=True, exclude_none=True))
