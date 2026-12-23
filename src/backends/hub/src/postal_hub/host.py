import os
from pathlib import Path
from urllib.parse import urlsplit
from uuid import UUID

from fastapi import APIRouter, FastAPI, Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import FileResponse, RedirectResponse
from starlette.staticfiles import StaticFiles
from starlette.types import ASGIApp

from postal_hub.catalog import Catalog, released_catalog
from postal_hub.identity import Registration, ingress_identity
from postal_hub.local_sign_in import ORIGIN, LocalSignIn
from postal_hub.uc004.api import router as uc004_router

router = APIRouter()
router.include_router(uc004_router)


@router.get(
    "/api/catalog",
    responses={
        401: {"description": "Sign-in required"},
        403: {"description": "Presenter access required"},
    },
)
async def catalog(request: Request) -> Catalog:
    manifest: Catalog = request.app.state.catalog
    return manifest


class PresenterGate(BaseHTTPMiddleware):
    def __init__(
        self,
        app: ASGIApp,
        *,
        registration: Registration,
        origin: str,
        local: LocalSignIn | None,
    ) -> None:
        super().__init__(app)
        self.registration = registration
        self.origin = origin
        self.local = local

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        response = await self._authorise(request, call_next)
        response.headers["Cache-Control"] = "no-store"
        response.headers.setdefault("Referrer-Policy", "no-referrer")
        return response

    async def _authorise(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        if request.headers.getlist("host") != [urlsplit(self.origin).netloc]:
            return Response(status_code=400)
        if request.method not in {"GET", "HEAD", "OPTIONS"} and request.headers.getlist(
            "origin"
        ) != [self.origin]:
            return Response(status_code=403)

        if self.local is not None:
            if not request.client or request.client.host not in {"127.0.0.1", "::1"}:
                return Response(status_code=403)
            result = await self.local.authenticate(request)
            if isinstance(result, Response):
                return result
            identity = result
        else:
            principal = ingress_identity(request.headers)
            if principal is None:
                return Response(status_code=401)
            identity = principal
        if not identity.permits(self.registration):
            return Response(status_code=403)
        return await call_next(request)


def create_app() -> FastAPI:
    try:
        registration = Registration(
            UUID(os.environ["AZURE_TENANT_ID"]), UUID(os.environ["HUB_CLIENT_ID"])
        )
        if not registration.tenant.int or not registration.client.int:
            raise ValueError
    except (KeyError, ValueError):
        raise RuntimeError("Missing or invalid hub registration") from None

    mode = os.getenv("HUB_AUTH_MODE")
    local = None
    if mode == "local" and not os.getenv("CONTAINER_APP_NAME"):
        origin = ORIGIN
        local = LocalSignIn(registration)
    elif mode == "container-apps" and os.getenv("CONTAINER_APP_NAME"):
        origin = os.getenv("HUB_ORIGIN", "")
        parsed = urlsplit(origin)
        if not parsed.hostname or origin != f"https://{parsed.hostname}":
            raise RuntimeError("HUB_ORIGIN must be the exact HTTPS hub origin")
    else:
        raise RuntimeError("Missing or invalid hub authentication mode")

    app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)
    app.state.catalog = released_catalog()
    app.add_middleware(
        PresenterGate, registration=registration, origin=origin, local=local
    )
    app.include_router(router)

    @app.post("/auth/logout", include_in_schema=False)
    async def logout(request: Request) -> Response:
        response = (
            local.logout(request)
            if local
            else RedirectResponse("/.auth/logout", status_code=303)
        )
        response.headers["Clear-Site-Data"] = '"cache", "storage"'
        return response

    frontend = os.getenv("HUB_FRONTEND_DIR")
    if frontend:
        dist = Path(frontend).resolve(strict=True)
        index = dist / "index.html"
        if not index.is_file():
            raise RuntimeError("Missing compiled frontend entry point")
        app.mount("/assets", StaticFiles(directory=dist / "assets"))

        async def page() -> FileResponse:
            # A no-referrer document makes the browser send Origin: null on form POSTs.
            return FileResponse(index, headers={"Referrer-Policy": "same-origin"})

        app.add_api_route("/", page, include_in_schema=False)
        for demo in app.state.catalog.demos:
            app.add_api_route(demo.route, page, include_in_schema=False)
    else:

        @app.get("/", include_in_schema=False)
        async def root() -> RedirectResponse:
            return RedirectResponse("/api/catalog", status_code=303)

    return app
