"""Server-selected inputs and an immutable, replica-local cache of original readings."""

import logging
import os
import re
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from struct import unpack
from threading import Condition
from typing import Literal

from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.pipeline.policies import RedirectPolicy, RetryPolicy
from azure.identity import DefaultAzureCredential
from cachetools import LRUCache, cached
from pydantic import BaseModel, ConfigDict, Field

from postal_hub.uc004.evidence import Reading, extract, normalize

INPUTS = Path("data/synthetic/uc-004/inputs")
API_VERSION = "2024-11-30"
MAPPING_VERSION = "1"

# Credential chains can log the entire CLI or managed identity failure before raising.
logging.getLogger("azure.identity").setLevel(logging.CRITICAL + 1)

type Language = Literal["de", "fr", "it", "en"]


class Context(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)

    case: str = Field(pattern=r"^[A-G]$")
    language: Language
    perspective: Literal["service"]
    revision: int = Field(ge=0, le=2**31 - 1)


class Replay(BaseModel):
    field: Literal["D1.value"]
    reading: str


class Case(BaseModel):
    pages: dict[str, str]
    replay: Replay | None = None


class Manifest(BaseModel):
    cases: dict[str, Case]
    pages: dict[str, dict[str, str]]
    transcripts: dict[str, str]


class EvidencePage(BaseModel, frozen=True):
    id: str
    fields: tuple[Reading, ...]


class Analysis(Context):
    evidenceId: str
    pages: tuple[EvidencePage, ...]


def manifest() -> Manifest:
    return Manifest.model_validate_json((INPUTS / "manifest.json").read_bytes())


def image(case: Case, page: str) -> bytes:
    filename = case.pages[page]
    if not re.fullmatch(r"[A-G]-(D[12]|F1)\.png", filename) or filename[2:4] != page:
        raise ValueError("Invalid manifest entry")
    path = INPUTS / filename
    if path.is_symlink():
        raise ValueError("Invalid input")
    data = path.read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n") or len(data) < 24:
        raise ValueError("Expected an original PNG")
    return data


def credential() -> DefaultAzureCredential:
    hosted = os.environ["HUB_AUTH_MODE"] == "container-apps"
    return DefaultAzureCredential(
        managed_identity_client_id=None,
        exclude_managed_identity_credential=not hosted,
        exclude_cli_credential=hosted,
        exclude_environment_credential=True,
        exclude_workload_identity_credential=True,
        exclude_developer_cli_credential=True,
        exclude_powershell_credential=True,
        exclude_visual_studio_code_credential=True,
        exclude_shared_token_cache_credential=True,
        exclude_broker_credential=True,
    )


def _key(model: str, png: bytes) -> tuple[str, str, str, str]:
    return sha256(png).hexdigest(), model, API_VERSION, MAPPING_VERSION


@cached(cache=LRUCache(maxsize=12), key=_key, condition=Condition())
def _read(model: str, png: bytes) -> tuple[Reading, ...]:
    endpoint = os.getenv("UC004_DOCUMENT_ENDPOINT", "")
    if not re.fullmatch(
        r"https://[a-z0-9-]+\.cognitiveservices\.azure\.com/?", endpoint
    ):
        raise ValueError("Missing or invalid analysis endpoint")
    with (
        credential() as identity,
        DocumentIntelligenceClient(
            endpoint,
            identity,
            api_version=API_VERSION,
            retry_policy=RetryPolicy(retry_total=0),
            redirect_policy=RedirectPolicy(permit_redirects=False),
            connection_timeout=5,
            read_timeout=15,
        ) as client,
    ):
        poller = client.begin_analyze_document(
            model, BytesIO(png), string_index_type="unicodeCodePoint"
        )
        result = poller.result(timeout=40)
        if not poller.done() or not result:
            raise TimeoutError
        if result.api_version != API_VERSION or result.model_id != model:
            raise ValueError("Unexpected analysis")
        return extract(result, unpack(">II", png[16:24]))


def _replay(field: Reading, replay: Replay) -> Reading:
    if field.status != "candidate":
        return field
    return field.model_copy(
        update={
            "raw": replay.reading,
            "normalized": normalize(field.name, replay.reading),
            "simulated": True,
        }
    )


def analyse(context: Context) -> Analysis:
    case = manifest().cases[context.case]
    pages = []
    version = sha256(context.case.encode())
    for page in case.pages:
        png = image(case, page)
        model = "prebuilt-invoice" if page == "F1" else "prebuilt-layout"
        fields = _read(model, png)
        version.update(".".join(_key(model, png)).encode())
        original = EvidencePage(id=page, fields=fields)
        version.update(original.model_dump_json().encode())
        if context.case == "E" and case.replay:
            replay = case.replay
            version.update(replay.model_dump_json().encode())
            fields = tuple(
                _replay(f, replay) if f"{page}.{f.name}" == replay.field else f
                for f in fields
            )
        pages.append(EvidencePage(id=page, fields=fields))
    return Analysis(
        case=context.case,
        language=context.language,
        perspective=context.perspective,
        revision=context.revision,
        evidenceId=version.hexdigest(),
        pages=tuple(pages),
    )
