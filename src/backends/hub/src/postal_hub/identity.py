import base64
import time
from dataclasses import dataclass
from uuid import UUID

from pydantic import BaseModel, Field, JsonValue
from starlette.datastructures import Headers


@dataclass(frozen=True)
class Registration:
    tenant: UUID
    client: UUID

    @property
    def authority(self) -> str:
        return f"https://login.microsoftonline.com/{self.tenant}"


class Identity(BaseModel):
    tid: UUID
    aud: UUID
    iss: str
    oid: UUID
    exp: int
    roles: list[str] = Field(default_factory=list)
    idtyp: str | None = None
    sid: UUID | None = None

    def permits(self, registration: Registration) -> bool:
        return (
            self.tid == registration.tenant
            and self.aud == registration.client
            and self.iss == f"{registration.authority}/v2.0"
            and self.oid.int != 0
            and self.exp > time.time()
            and "Presenter" in self.roles
            and (
                self.idtyp == "user"
                or (self.idtyp is None and self.sid is not None and self.sid.int != 0)
            )
        )


class Claim(BaseModel):
    typ: str
    val: JsonValue


class Principal(BaseModel):
    auth_typ: str | None = None
    claims: list[Claim]


_ENTRA_PROVIDERS = {"aad", "azureactivedirectory"}
_FOREIGN_PROVIDERS = {
    "apple",
    "facebook",
    "github",
    "google",
    "microsoftaccount",
    "twitter",
    "x",
}
_MAPPED = {
    "http://schemas.microsoft.com/identity/claims/tenantid": "tid",
    "http://schemas.microsoft.com/identity/claims/objectidentifier": "oid",
    "http://schemas.microsoft.com/ws/2008/06/identity/claims/role": "roles",
    "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/sid": "sid",
}


def ingress_identity(headers: Headers) -> Identity | None:
    """Read only the platform-injected principal behind authenticated ingress."""
    principals = headers.getlist("x-ms-client-principal")
    providers = headers.getlist("x-ms-client-principal-idp")
    if len(principals) != 1 or len(providers) > 1:
        return None
    if providers and providers[0].strip().lower() not in _ENTRA_PROVIDERS:
        return None
    try:
        encoded = principals[0]
        if "=" not in encoded:
            encoded += "=" * (-len(encoded) % 4)
        raw = base64.b64decode(encoded, altchars=b"-_", validate=True)
        principal = Principal.model_validate_json(raw)
        # auth_typ can name a handler, not a provider. Identity.permits always
        # requires BOTH the exact issuer and audience, even with an Entra header.
        if (principal.auth_typ or "").strip().lower() in _FOREIGN_PROVIDERS:
            return None

        roles: list[JsonValue] = []
        fields: dict[str, object] = {"roles": roles}
        for claim in principal.claims:
            name = _MAPPED.get(claim.typ, claim.typ)
            if name not in Identity.model_fields:
                continue
            value = claim.val
            if name == "roles":
                roles.extend(value if isinstance(value, list) else [value])
            elif name in fields:
                return None
            elif isinstance(value, str) or (name == "exp" and type(value) is int):
                fields[name] = value
            else:
                return None
        return Identity.model_validate(fields)
    except ValueError:
        return None
