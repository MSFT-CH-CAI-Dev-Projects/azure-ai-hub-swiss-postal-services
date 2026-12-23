# Backends

Put each independently runnable API, worker, or service in its own folder here. Keep Azure AI integration code with the service that uses it. Link each use case spec to its implementation once it exists.

## Shared hub toolchain

From `src/backends/hub` with Python 3.12 and uv 0.12.22:

```sh
uv sync --locked
uv run --locked ruff format --check .
uv run --locked ruff check .
uv run --locked mypy src tests
uv run --locked pytest -q
uv build --wheel
```

The wheel contains the host, [release manifest](hub/src/postal_hub/releases.json) and offline OpenAPI exporter. Run the [frontend checks](../frontends/README.md#shared-hub-toolchain) after changing the API. Repository checks compare releases with Implemented specifications, bilingual workshop references and perspective translations with the profile.

## Protected host

Only individually assigned users of the single-tenant `Presenter` role may access the hub. The registration must require assignment and restrict this role to users. Neither developer Azure credentials nor a workflow perspective grants access. Keep environment values in the ignored `.azure/<environment>/.env` and inject them into the process; do not print them. Both modes need `AZURE_TENANT_ID` and `HUB_CLIENT_ID`. The latter is the **sign-in app registration**, never a managed identity. The hub uses a system-assigned identity for service access and does not set `AZURE_CLIENT_ID`.

### Local sign-in

Register `http://localhost:8000/auth/callback` as a mobile and desktop (public client) redirect for the app. Set `HUB_AUTH_MODE=local`. From `src/backends/hub` run one worker on loopback, without proxy headers or request logging (the callback carries a code):

```sh
uv run --locked uvicorn postal_hub.host:create_app --factory --host 127.0.0.1 --port 8000 --no-proxy-headers --no-access-log
```

Open `http://localhost:8000/` to sign in. MSAL handles the interactive code flow with PKCE and nonce validation. The browser receives only opaque HTTP-only handles; the one-use login expires after five minutes. Sessions expire at token expiry or after one hour, whichever comes first, and disappear on restart. No local identity headers, test login, anonymous API or Vite server. Without a registration use the offline tests above, not a running demo.

### Container Apps

Use `HUB_AUTH_MODE=container-apps` only behind **required** Container Apps Entra authentication. The platform supplies `CONTAINER_APP_NAME`. Set `HUB_ORIGIN` to the exact external HTTPS origin without a trailing slash. No alternate listener, ingress exclusions or direct access to the container: the platform must validate issuer and audience and strip external identity headers before injecting `X-MS-CLIENT-PRINCIPAL` and the optional `X-MS-CLIENT-PRINCIPAL-IDP`. The app does not verify a signature on those headers. Use TCP probes and disable access logs.

`auth_typ` can name an authentication handler rather than the identity provider. Do not require the literal `aad`. A supplied provider header must be a single `aad` or `AzureActiveDirectory` (case-insensitive). Reject known foreign providers and conflicting evidence. Missing, generic or unfamiliar handlers still require **both** the exact tenant v2 issuer and sign-in audience, as do recognised handlers.

Before release, rehearse the ingress mapping for the configured tenant, issuer, audience, expiry, user object ID, exact `Presenter` role and user session (`sid` or explicit `idtyp=user`). Deny app identities, missing user evidence and ambiguous claims. Verify individual assignment and these claims against real sign-in without recording values. See the [foundation plan](../../docs/implementation/hub-foundation.md#verification).

### Serving content

`GET /api/catalog` lists only packaged releases. Without `HUB_FRONTEND_DIR`, `/` redirects signed-in presenters to that endpoint. With it, point only to a compiled distribution containing `index.html` and `assets/`. The host serves the entry page at `/` and released paths; it never mounts the project or a fixture directory. All responses are marked `no-store`.

All mutations require the exact configured `Origin`. Only the protected HTML document uses `Referrer-Policy: same-origin`: the browser can send the form's origin without sending referrers to other sites. Do not override it in the HTML with `no-referrer`, which makes the form send `Origin: null`. Other responses, including authentication redirects, use `no-referrer`.

The shell discards the open view on submission and lets the browser send a top-level `POST /auth/logout`. Local sign-out invalidates the session and returns 204, leaving the [sign-in prompt](../../docs/design-system.md#sign-out) in place. Hosted sign-out redirects to the platform logout endpoint. Verify sign-out with a new protected request, not just the disappearance of the page.
