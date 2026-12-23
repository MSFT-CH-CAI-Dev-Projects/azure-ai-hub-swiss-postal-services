from azure.core.exceptions import AzureError
from fastapi import APIRouter, HTTPException, Response
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel

from postal_hub.uc004.comparison import Finding, ReviewRequest, StaleEvidence, compare
from postal_hub.uc004.documents import Analysis, Context, analyse, image, manifest
from postal_hub.uc004.drafting import Draft, draft

router = APIRouter(
    prefix="/api/uc-004",
    responses={
        401: {"description": "Sign-in required"},
        403: {"description": "Presenter and same-origin access required"},
        503: {"description": "Evidence unavailable"},
    },
)


class CaseSummary(BaseModel):
    id: str
    labelKey: str
    pages: list[str]


@router.get("/cases")
def list_cases() -> list[CaseSummary]:
    try:
        return [
            CaseSummary(id=key, labelKey=f"case{key}", pages=list(case.pages))
            for key, case in manifest().cases.items()
        ]
    except (OSError, ValueError):
        raise HTTPException(503, "inputs_unavailable") from None


class Transcript(BaseModel):
    language: str
    text: str


@router.get(
    "/cases/{case}/transcripts", responses={404: {"description": "Unknown case"}}
)
def get_transcripts(case: str) -> dict[str, Transcript]:
    try:
        source = manifest()
        if case not in source.cases:
            raise HTTPException(404, "unknown_case")
        return {
            page: Transcript(
                language=source.pages[page]["language"], text=source.transcripts[name]
            )
            for page, name in source.cases[case].pages.items()
        }
    except (KeyError, OSError, ValueError):
        raise HTTPException(503, "inputs_unavailable") from None


@router.get(
    "/cases/{case}/pages/{page}",
    response_class=Response,
    responses={
        200: {
            "content": {"image/png": {"schema": {"type": "string", "format": "binary"}}}
        },
        404: {"description": "Unknown case or page"},
    },
)
def get_page(case: str, page: str) -> Response:
    try:
        return Response(image(manifest().cases[case], page), media_type="image/png")
    except KeyError:
        raise HTTPException(404, "unknown_page") from None
    except (OSError, ValueError):
        raise HTTPException(503, "inputs_unavailable") from None


@router.post("/analyse")
def read_evidence(context: Context) -> Analysis:
    try:
        return analyse(context)
    except (AzureError, OSError, ValueError, KeyError, TypeError, AttributeError):
        raise HTTPException(503, "analysis_unavailable") from None


class ReviewResult(Context, Finding, Draft):
    evidenceId: str


@router.post("/review", responses={409: {"description": "Review fresh evidence"}})
def review(request: ReviewRequest) -> ReviewResult:
    analysis = read_evidence(request)
    try:
        finding = compare(analysis, request)
    except StaleEvidence:
        raise HTTPException(409, "stale_evidence") from None
    except (ValueError, TypeError):
        raise RequestValidationError(
            [
                {
                    "loc": ["body", "fields"],
                    "msg": "invalid_review",
                    "type": "value_error",
                }
            ]
        ) from None
    wording = draft(request, finding)
    return ReviewResult(
        case=analysis.case,
        revision=analysis.revision,
        language=analysis.language,
        perspective=analysis.perspective,
        evidenceId=analysis.evidenceId,
        **finding.model_dump(),
        **wording.model_dump(),
    )
