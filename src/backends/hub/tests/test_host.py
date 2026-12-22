import base64
import json
import time
from pathlib import Path
from unittest.mock import Mock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from postal_hub.catalog import Catalog
from postal_hub.host import create_app
from postal_hub.local_sign_in import CALLBACK, ORIGIN

HOST = "https://hub.example.org"
CATALOG = "/api/catalog"
HEADER = "X-MS-CLIENT-PRINCIPAL"


@pytest.fixture
def claims(monkeypatch: pytest.MonkeyPatch) -> dict[str, object]:
    tenant, client = str(uuid4()), str(uuid4())
    monkeypatch.setenv("AZURE_TENANT_ID", tenant)
    monkeypatch.setenv("HUB_CLIENT_ID", client)
    monkeypatch.setenv("HUB_AUTH_MODE", "container-apps")
    monkeypatch.setenv("CONTAINER_APP_NAME", "example")
    monkeypatch.setenv("HUB_ORIGIN", HOST)
    return {
        "tid": tenant,
        "iss": f"https://login.microsoftonline.com/{tenant}/v2.0",
        "aud": client,
        "oid": str(uuid4()),
        "sid": str(uuid4()),
        "roles": ["Presenter"],
        "exp": int(time.time()) + 300,
    }


def principal(claims: dict[str, object]) -> str:
    mapped = {
        "roles": "http://schemas.microsoft.com/ws/2008/06/identity/claims/role",
        "tid": "http://schemas.microsoft.com/identity/claims/tenantid",
        "oid": "http://schemas.microsoft.com/identity/claims/objectidentifier",
    }
    values = [
        {"typ": mapped.get(name, name), "val": str(value)}
        for name, field in claims.items()
        for value in (field if isinstance(field, list) else [field])
    ]
    payload = json.dumps({"auth_typ": "aad", "claims": values})
    return base64.b64encode(payload.encode()).decode()


def local_client(
    monkeypatch: pytest.MonkeyPatch, claims: dict[str, object]
) -> TestClient:
    monkeypatch.setenv("HUB_AUTH_MODE", "local")
    monkeypatch.delenv("CONTAINER_APP_NAME")
    msal = Mock()
    msal.initiate_auth_code_flow.return_value = {
        "state": "synthetic-state",
        "auth_uri": "https://login.example.org/",
    }
    msal.acquire_token_by_auth_code_flow.return_value = {"id_token_claims": claims}
    monkeypatch.setattr(
        "postal_hub.local_sign_in.PublicClientApplication", Mock(return_value=msal)
    )
    return TestClient(
        create_app(),
        base_url=ORIGIN,
        client=("127.0.0.1", 8001),
        follow_redirects=False,
    )


def test_protection_precedes_routing(claims: dict[str, object]) -> None:
    with TestClient(create_app(), base_url=HOST) as browser:
        for path in (
            "/",
            CATALOG,
            "/assets/app.js",
            "/fixtures/a",
            "/docs",
            "/openapi.json",
        ):
            denied = browser.get(path)
            assert denied.status_code == 401
            assert denied.content == b""
        assert browser.get(CATALOG, headers={HEADER: "malformed"}).status_code == 401
        browser.headers[HEADER] = principal(claims)
        response = browser.get(CATALOG)
        assert response.status_code == 200
        assert response.json() == {"demos": []}
        assert response.headers["cache-control"] == "no-store"
        assert browser.get("/openapi.json").status_code == 404
        assert browser.get("/docs").status_code == 404


def test_only_packaged_releases_are_returned(
    claims: dict[str, object], monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    (tmp_path / "index.html").write_text("synthetic page")
    (tmp_path / "assets").mkdir()
    (tmp_path / "assets/app.js").write_text("synthetic asset")
    monkeypatch.setenv("HUB_FRONTEND_DIR", str(tmp_path))
    manifest = {
        "demos": [
            {
                "id": "uc-901",
                "titleKey": "sample.title",
                "route": "/sample",
                "perspectives": ["service"],
            }
        ]
    }
    monkeypatch.setattr(
        "postal_hub.host.released_catalog", lambda: Catalog.model_validate(manifest)
    )
    app = create_app()

    @app.get("/fixtures/a")
    def fixture() -> str:
        return "synthetic fixture"

    with TestClient(app, base_url=HOST) as browser:
        for path in ("/", "/sample", "/assets/app.js", "/fixtures/a"):
            denied = browser.get(path)
            assert denied.status_code == 401 and not denied.content
            permitted = browser.get(path, headers={HEADER: principal(claims)})
            assert permitted.status_code == 200 and "synthetic" in permitted.text
            assert permitted.headers["cache-control"] == "no-store"
        browser.headers[HEADER] = principal(claims)
        assert browser.get(CATALOG).json() == manifest
        assert browser.get("/unreleased").status_code == 404
        assert browser.post("/auth/logout").status_code == 403
        logout = browser.post(
            "/auth/logout", headers={"Origin": HOST}, follow_redirects=False
        )
        assert (
            logout.status_code == 303 and logout.headers["location"] == "/.auth/logout"
        )


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("roles", []),
        ("roles", ["service"]),
        ("tid", str(uuid4())),
        ("aud", str(uuid4())),
        ("iss", "https://example.org/"),
        ("idtyp", "app"),
        ("sid", None),
        ("exp", 1),
    ],
    ids=[
        "unassigned",
        "perspective",
        "tenant",
        "audience",
        "issuer",
        "app-only",
        "no-user",
        "expired",
    ],
)
def test_both_adapters_require_current_presenter(
    claims: dict[str, object], monkeypatch: pytest.MonkeyPatch, name: str, value: object
) -> None:
    if value is None:
        del claims[name]
    else:
        claims[name] = value
    with TestClient(create_app(), base_url=HOST) as hosted:
        assert (
            hosted.get(CATALOG, headers={HEADER: principal(claims)}).status_code == 403
        )
    with local_client(monkeypatch, claims) as local:
        assert local.get("/").status_code == 303
        assert (
            local.get(f"{CALLBACK}?code=test&state=synthetic-state").status_code == 403
        )
        assert local.get(CATALOG).status_code == 401


def test_local_login_is_browser_bound_and_logout_clears_session(
    claims: dict[str, object], monkeypatch: pytest.MonkeyPatch
) -> None:
    callback = f"{CALLBACK}?code=test&state=synthetic-state"
    with local_client(monkeypatch, claims) as browser:
        assert (
            browser.get(CATALOG, headers={HEADER: principal(claims)}).status_code == 401
        )
        assert browser.get(callback).status_code == 401
        assert browser.get("/").status_code == 303
        assert browser.get(f"{CALLBACK}?code=test&state=wrong").status_code == 401
        assert browser.get(callback).status_code == 401
        assert browser.get("/").status_code == 303
        assert browser.get(callback).status_code == 303
        assert browser.get(callback).status_code == 401
        assert browser.get(CATALOG).status_code == 200
        assert browser.post("/auth/logout", headers={"Origin": HOST}).status_code == 403
        assert browser.get(CATALOG).status_code == 200
        assert (
            browser.post("/auth/logout", headers={"Origin": ORIGIN}).status_code == 204
        )
        assert browser.get(CATALOG).status_code == 401


@pytest.mark.parametrize(
    "missing",
    [
        "AZURE_TENANT_ID",
        "HUB_CLIENT_ID",
        "HUB_AUTH_MODE",
        "HUB_ORIGIN",
        "CONTAINER_APP_NAME",
    ],
)
def test_missing_configuration_prevents_startup(
    claims: dict[str, object], monkeypatch: pytest.MonkeyPatch, missing: str
) -> None:
    monkeypatch.delenv(missing)
    with pytest.raises(RuntimeError):
        create_app()
