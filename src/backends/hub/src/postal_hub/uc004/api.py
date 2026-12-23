from azure.core.exceptions import AzureError
from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel

from postal_hub.uc004.documents import Analysis, Context, analyse, cases, image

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
            for key, case in cases().items()
        ]
    except (OSError, ValueError):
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
        return Response(image(cases()[case], page), media_type="image/png")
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
