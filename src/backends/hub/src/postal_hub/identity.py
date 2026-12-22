import base64
import time
from collections import defaultdict
from dataclasses import dataclass
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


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
    val: str


class Principal(BaseModel):
    auth_typ: Literal["aad"]
    claims: list[Claim]


_MAPPED = {
    "http://schemas.microsoft.com/identity/claims/tenantid": "tid",
    "http://schemas.microsoft.com/identity/claims/objectidentifier": "oid",
    "http://schemas.microsoft.com/ws/2008/06/identity/claims/role": "roles",
    "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/sid": "sid",
}


def ingress_identity(headers: list[str]) -> Identity | None:
    """Read only the platform-injected principal behind authenticated ingress."""
    if len(headers) != 1:
        return None
    try:
        raw = base64.b64decode(headers[0], validate=True)
        principal = Principal.model_validate_json(raw)
        values: defaultdict[str, list[str]] = defaultdict(list)
        for claim in principal.claims:
            name = _MAPPED.get(claim.typ, claim.typ)
            if name in Identity.model_fields:
                values[name].append(claim.val)
        fields: dict[str, object] = {"roles": values.pop("roles", [])}
        for name, entries in values.items():
            if len(entries) != 1:
                return None
            fields[name] = entries[0]
        return Identity.model_validate(fields)
    except ValueError:
        return None
