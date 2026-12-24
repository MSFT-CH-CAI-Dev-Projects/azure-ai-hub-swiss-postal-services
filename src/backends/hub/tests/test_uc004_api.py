import json
from collections.abc import Iterator
from contextlib import nullcontext
from unittest.mock import Mock

import pytest
from azure.core.exceptions import ClientAuthenticationError, HttpResponseError
from azure.identity import AzureCliCredential, CredentialUnavailableError
from fastapi.testclient import TestClient
from test_host import HEADER, HOST, principal
from test_host import claims as claims  # noqa: PLC0414 - register the host fixture here
from uc004_analysis import FIXTURES, DocumentAnalysisDouble, _analysis

from postal_hub.host import create_app
from postal_hub.uc004 import documents
from postal_hub.uc004.documents import Analysis, Context
from postal_hub.uc004.evidence import extract

API = "/api/uc-004"
CONTEXT = {"case": "A", "language": "de", "perspective": "service", "revision": 1}


@pytest.fixture
def client(
    monkeypatch: pytest.MonkeyPatch, claims: dict[str, object]
) -> Iterator[TestClient]:
    monkeypatch.chdir(FIXTURES.parents[2])
    monkeypatch.delenv("UC004_DOCUMENT_ENDPOINT", raising=False)
    documents._read.cache_clear()
    with TestClient(
        create_app(), base_url=HOST, headers={HEADER: principal(claims), "Origin": HOST}
    ) as browser:
        yield browser
    documents._read.cache_clear()


@pytest.fixture
def service(monkeypatch: pytest.MonkeyPatch) -> DocumentAnalysisDouble:
    double = DocumentAnalysisDouble()
    monkeypatch.setenv(
        "UC004_DOCUMENT_ENDPOINT", "https://example.cognitiveservices.azure.com/"
    )
    monkeypatch.setattr(documents, "credential", Mock(return_value=nullcontext()))
    monkeypatch.setattr(
        documents, "DocumentIntelligenceClient", Mock(return_value=nullcontext(double))
    )
    return double


def test_presenter_check_precedes_evidence_and_inference(
    client: TestClient, claims: dict[str, object], service: DocumentAnalysisDouble
) -> None:
    paths = [f"{API}/cases", f"{API}/cases/A/pages/D1", f"{API}/cases/A/transcripts"]
    del client.headers[HEADER]
    for status in (401, 403):
        for path in paths:
            assert client.get(path).status_code == status
        assert client.post(f"{API}/analyse", json=CONTEXT).status_code == status
        assert client.post(f"{API}/review", json={}).status_code == status
        client.headers[HEADER] = principal({**claims, "roles": []})
    client.headers[HEADER] = principal(claims)
    del client.headers["Origin"]
    assert client.post(f"{API}/analyse", json=CONTEXT).status_code == 403
    assert client.post(f"{API}/review", json={}).status_code == 403
    assert not service.calls


def test_presenter_sees_only_original_pages_for_selected_case(
    client: TestClient,
) -> None:
    response = client.get(f"{API}/cases")
    assert response.headers["cache-control"] == "no-store"
    cases = response.json()
    assert [case["id"] for case in cases] == list("ABCDEFG")
    originals = FIXTURES / "inputs"
    manifest = json.loads((originals / "manifest.json").read_bytes())
    for case in cases:
        assert set(case) == {"id", "labelKey", "pages"}
        images = manifest["cases"][case["id"]]["pages"]
        assert case["pages"] == list(images)
        for page in case["pages"]:
            result = client.get(f"{API}/cases/{case['id']}/pages/{page}")
            assert result.headers["content-type"] == "image/png"
            assert result.headers["cache-control"] == "no-store"
            assert result.content == (originals / images[page]).read_bytes()
    for path in (
        "A/pages/D2",
        "B/pages/manifest.json",
        "C/pages/F-F1.png",
        "X/pages/F1",
    ):
        assert client.get(f"{API}/cases/{path}").status_code == 404
    assert client.get("/data/synthetic/uc-004/inputs/A-F1.png").status_code == 404
    (released,) = client.get("/api/catalog").json()["demos"]
    assert released["id"] == "uc-004" and released["route"] == "/demos/uc-004"


def test_transcripts_are_case_scoped_originals_not_ai_readings(
    client: TestClient, service: DocumentAnalysisDouble
) -> None:
    for case in "CDE":
        response = client.get(f"{API}/cases/{case}/transcripts")
        assert response.headers["cache-control"] == "no-store"
        pages = response.json()
        assert set(pages) == ({"D1", "D2", "F1"} if case == "C" else {"D1", "F1"})
        assert pages["F1"]["language"] == "fr"
        assert pages["D1"]["language"] == "de"
        if case == "E":
            assert "Wert: CHF 80." in pages["D1"]["text"]
            assert "CHF 40" not in pages["D1"]["text"]
        if case == "D":
            assert "Wert: unleserlich." in pages["D1"]["text"]
    assert client.get(f"{API}/cases/X/transcripts").status_code == 404
    assert not service.calls


def test_unexpected_context_and_client_sources_do_not_call_azure(
    client: TestClient, service: DocumentAnalysisDouble
) -> None:
    for extra in (
        {"case": "../A"},
        {"language": "es"},
        {"perspective": "operations"},
        {"revision": -1},
        {"revision": True},
        {"url": "https://example.org"},
    ):
        assert (
            client.post(f"{API}/analyse", json={**CONTEXT, **extra}).status_code == 422
        )
    assert not service.calls


@pytest.mark.parametrize("case", ["A", "B"])
def test_reviewable_regions_follow_headers_not_named_amount_or_column_position(
    client: TestClient, service: DocumentAnalysisDouble, case: str
) -> None:
    request = {**CONTEXT, "case": case}
    response = client.post(f"{API}/analyse", json=request)
    assert response.status_code == 200
    data = response.json()
    assert {k: data[k] for k in request} == request
    assert service.calls == [f"{case}-D1", f"{case}-F1"]
    assert "pages" in data and len(data["pages"]) == 2
    declaration, invoice = [
        {f["name"]: f for f in page["fields"]} for page in data["pages"]
    ]
    for field in (*declaration.values(), *invoice.values()):
        assert field["status"] == "candidate" and not field["simulated"]
        assert len(field["polygon"]) == 8
        assert all(0 <= p <= 1 for p in field["polygon"])
    assert declaration["order"]["raw"] == "X7"
    assert invoice["order"]["raw"] == ("Z4" if case == "A" else "X7")
    assert declaration["valueLabel"]["raw"] == ("Wert" if case == "A" else "Gesamtwert")
    assert (
        declaration["quantity"]["normalized"] == invoice["quantity"]["normalized"] == 2
    )
    assert invoice["unitPrice"]["normalized"] == {"currency": "CHF", "minor": 4000}
    assert invoice["total"]["normalized"] == {"currency": "CHF", "minor": 8000}
    assert (invoice["unitPrice"]["polygon"][0] > invoice["quantity"]["polygon"][0]) == (
        case == "A"
    )
    assert declaration["value"]["polygon"][0] > declaration["valueLabel"]["polygon"][2]


def test_only_line_items_on_the_merchandise_row_are_cross_checked() -> None:
    result = _analysis("F", "prebuilt-invoice", "F1")
    item = {f.name: f for f in extract(result, (1200, 800))}["item"]
    assert item.status == "candidate" and item.normalized == "cahiers"
    assert result.documents and result.documents[0].fields
    lines = result.documents[0].fields["Items"].value_array or []
    description = (lines[0].value_object or {})["Description"]
    description.content = description.value_string = "stylos"
    item = {f.name: f for f in extract(result, (1200, 800))}["item"]
    assert item.status == "conflict" and item.normalized is None


def test_replay_after_eviction_never_replaces_cache_or_image(
    client: TestClient, service: DocumentAnalysisDouble
) -> None:
    request = {**CONTEXT, "case": "E"}
    first = client.post(f"{API}/analyse", json=request).json()
    page = client.get(f"{API}/cases/E/pages/D1").content
    original = documents._read("prebuilt-layout", page)
    assert next(f for f in original if f.name == "value").raw == "CHF 80"
    assert not any(f.simulated for f in original)
    replay = [f for p in first["pages"] for f in p["fields"] if f["simulated"]]
    assert len(replay) == 1 and replay[0]["raw"] == "CHF 40"
    documents._read.cache_clear()
    assert client.post(f"{API}/analyse", json=request).json() == first
    assert client.get(f"{API}/cases/E/pages/D1").content == page
    client.post(f"{API}/analyse", json=CONTEXT)
    assert service.calls == ["E-D1", "A-F1", "E-D1", "A-F1", "A-D1"]


def test_missing_configuration_does_not_block_originals(client: TestClient) -> None:
    assert client.post(f"{API}/analyse", json=CONTEXT).status_code == 503
    assert client.get(f"{API}/cases/A/pages/F1").status_code == 200


def test_service_failures_are_sanitized_and_retry_is_explicit(
    client: TestClient, service: DocumentAnalysisDouble, monkeypatch: pytest.MonkeyPatch
) -> None:
    failed = Mock(side_effect=[TimeoutError("private"), HttpResponseError("private")])
    with monkeypatch.context() as patch:
        patch.setattr(service, "begin_analyze_document", failed)
        for _ in range(2):
            response = client.post(f"{API}/analyse", json=CONTEXT)
            assert response.status_code == 503 and "private" not in response.text
            assert client.get(f"{API}/cases/A/pages/D1").status_code == 200
    assert failed.call_count == 2
    assert client.post(f"{API}/analyse", json=CONTEXT).status_code == 200


def test_credential_failure_does_not_log_identity_details(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    monkeypatch.setenv("HUB_AUTH_MODE", "local")
    denied = Mock(side_effect=CredentialUnavailableError("synthetic-private-marker"))
    monkeypatch.setattr(AzureCliCredential, "get_token", denied)
    monkeypatch.setattr(AzureCliCredential, "get_token_info", denied)
    with documents.credential() as identity, pytest.raises(ClientAuthenticationError):
        identity.get_token("https://example.invalid/.default")
    assert denied.called and "synthetic-private-marker" not in caplog.text


def test_obscured_field_has_no_inferred_value(
    client: TestClient, service: DocumentAnalysisDouble
) -> None:
    response = client.post(f"{API}/analyse", json={**CONTEXT, "case": "D"})
    result = Analysis.model_validate_json(response.content)
    value = next(f for f in result.pages[0].fields if f.name == "value")
    assert value.status == "unreadable" and value.raw is value.normalized is None
    assert not value.polygon


def test_language_and_revision_never_change_original_extraction(
    client: TestClient, service: DocumentAnalysisDouble
) -> None:
    context = Context.model_validate(CONTEXT)
    first = documents.analyse(context)
    second = documents.analyse(
        context.model_copy(update={"language": "fr", "revision": 2})
    )
    assert first.evidenceId == second.evidenceId and first.pages == second.pages
    assert service.calls == ["A-D1", "A-F1"]
