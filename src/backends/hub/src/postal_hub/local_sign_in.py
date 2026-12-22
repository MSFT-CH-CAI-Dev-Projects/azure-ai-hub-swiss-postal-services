import secrets
from typing import Protocol

from cachetools import TTLCache
from msal import PublicClientApplication  # type: ignore[import-untyped]
from requests import RequestException
from starlette.concurrency import run_in_threadpool
from starlette.requests import Request
from starlette.responses import RedirectResponse, Response

from postal_hub.identity import Identity, Registration

ORIGIN = "http://localhost:8000"
CALLBACK = "/auth/callback"
_FLOW = "hub_login"
_SESSION = "hub_session"


class PublicClient(Protocol):
    def initiate_auth_code_flow(
        self, scopes: list[str], *, redirect_uri: str
    ) -> dict[str, object]: ...

    def acquire_token_by_auth_code_flow(
        self, flow: dict[str, object], response: dict[str, str]
    ) -> dict[str, object]: ...


class LocalSignIn:
    """Loopback only. Keep the MSAL flow and validated user claims off the wire."""

    def __init__(self, registration: Registration) -> None:
        self.registration = registration
        try:
            self.client: PublicClient = PublicClientApplication(
                str(registration.client),
                authority=registration.authority,
                exclude_scopes=["offline_access"],
                timeout=10,
            )
        except (ValueError, RequestException):
            raise RuntimeError("Unable to initialise local Entra sign-in") from None
        self.flows: TTLCache[str, dict[str, object]] = TTLCache(maxsize=16, ttl=300)
        self.sessions: TTLCache[str, Identity] = TTLCache(maxsize=16, ttl=3600)

    async def authenticate(self, request: Request) -> Identity | Response:
        if request.method == "GET" and request.url.path == CALLBACK:
            return await self._complete(request)
        session = request.cookies.get(_SESSION, "")
        identity = self.sessions.get(session)
        if identity is not None and identity.permits(self.registration):
            return identity
        if request.method != "GET" or request.url.path != "/":
            return Response(status_code=401)

        flow = self.client.initiate_auth_code_flow(
            [], redirect_uri=f"{ORIGIN}{CALLBACK}"
        )
        uri = flow.get("auth_uri")
        if not isinstance(uri, str):
            return Response(status_code=503)
        handle = secrets.token_urlsafe()
        self.flows[handle] = flow
        redirect = RedirectResponse(uri, status_code=303)
        redirect.set_cookie(_FLOW, handle, httponly=True, samesite="lax", max_age=300)
        return redirect

    def logout(self, request: Request) -> Response:
        self.sessions.pop(request.cookies.get(_SESSION, ""), None)
        self.flows.pop(request.cookies.get(_FLOW, ""), None)
        response = Response(status_code=204)
        response.delete_cookie(_SESSION)
        response.delete_cookie(_FLOW)
        return response

    async def _complete(self, request: Request) -> Response:
        flow = self.flows.pop(request.cookies.get(_FLOW, ""), None)
        params = request.query_params
        if (
            not flow
            or params.getlist("state") != [flow.get("state")]
            or len(params.getlist("code")) != 1
            or "error" in params
        ):
            return Response(status_code=401)
        try:
            result = await run_in_threadpool(
                self.client.acquire_token_by_auth_code_flow, flow, dict(params)
            )
            if "error" in result:
                return Response(status_code=401)
            identity = Identity.model_validate(result.get("id_token_claims"))
        except ValueError:
            return Response(status_code=401)
        except RequestException:
            return Response(status_code=503)
        if not identity.permits(self.registration):
            return Response(status_code=403)
        handle = secrets.token_urlsafe()
        self.sessions[handle] = identity
        redirect = RedirectResponse("/", status_code=303)
        redirect.delete_cookie(_FLOW)
        redirect.set_cookie(_SESSION, handle, httponly=True, samesite="lax")
        return redirect
