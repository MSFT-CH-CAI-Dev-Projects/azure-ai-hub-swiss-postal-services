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

Use an approved registration with the public-client redirect `http://localhost:8000/auth/callback` and an individual Presenter assignment. Set `ENV_NAME` to the selected local `azd` environment name. Check privately that its ignored `.env` contains the two registration values above and that the shell does not override them. Without a registration use the offline tests, not a running demo.

After the [frontend setup](../frontends/README.md#shared-hub-toolchain), choose **one** build command from the repository root. Run `npm --prefix src/frontends/hub run build` once, or keep `npm --prefix src/frontends/hub run dev` running in another terminal while editing. Vite locks the build while watching. Stop the watcher with Ctrl+C before any separate build.

Wait for a successful build. To start or restart **just the protected host**, run this from the **repository root** with or without the watcher. Use one worker on loopback, without proxy headers or request logging (the callback carries a code):

```sh
HUB_AUTH_MODE=local HUB_FRONTEND_DIR="$PWD/src/frontends/hub/dist" \
  uv run --locked --project src/backends/hub --env-file ".azure/${ENV_NAME:?Set ENV_NAME}/.env" \
  uvicorn postal_hub.host:create_app --factory --host 127.0.0.1 --port 8000 \
  --workers 1 --no-proxy-headers --no-access-log
```

Open `http://localhost:8000/` to sign in, even though the listener binds to `127.0.0.1`. The registered host and port must match. MSAL handles the interactive code flow with PKCE and nonce validation. The browser receives only opaque HTTP-only handles; the one-use login expires after five minutes. Sessions expire at token expiry or after one hour, whichever comes first, and disappear on restart. No local identity headers, test login, anonymous API or Vite server.

If the page is missing, stop the host with Ctrl+C and check the selected build's output for errors. Once `dist/index.html` and `dist/assets/` are present, restart just the host. For a sign-in failure, check the selected registration, callback and assignment privately. Do not switch to hosted authentication locally. For Azure, use the [deployment and recovery procedure](../../docs/deployment.md#recovery-and-teardown).

### Container Apps

Use `HUB_AUTH_MODE=container-apps` only behind **required** Container Apps Entra authentication. The platform supplies `CONTAINER_APP_NAME`. Set `HUB_ORIGIN` to the exact external HTTPS origin without a trailing slash. No alternate listener, ingress exclusions or direct access to the container: the platform must validate issuer and audience and strip external identity headers before injecting `X-MS-CLIENT-PRINCIPAL` and the optional `X-MS-CLIENT-PRINCIPAL-IDP`. The app does not verify a signature on those headers. Use TCP probes and disable access logs.

`auth_typ` can name an authentication handler rather than the identity provider. Do not require the literal `aad`. A supplied provider header must be a single `aad` or `AzureActiveDirectory` (case-insensitive). Reject known foreign providers and conflicting evidence. Missing, generic or unfamiliar handlers still require **both** the exact tenant v2 issuer and sign-in audience, as do recognised handlers.

Before release, rehearse the ingress mapping for the configured tenant, issuer, audience, expiry, user object ID, exact `Presenter` role and user session (`sid` or explicit `idtyp=user`). Deny app identities, missing user evidence and ambiguous claims. Verify individual assignment and these claims against real sign-in without recording values. See the [foundation plan](../../docs/implementation/hub-foundation.md#verification).

### Serving content

`GET /api/catalog` lists only packaged releases. Without `HUB_FRONTEND_DIR`, `/` redirects signed-in presenters to that endpoint. With it, point only to a compiled distribution containing `index.html` and `assets/`. The host serves the entry page at `/` and released paths; it never mounts the project or a fixture directory. All responses are marked `no-store`.

All mutations require the exact configured `Origin`. Only the protected HTML document uses `Referrer-Policy: same-origin`: the browser can send the form's origin without sending referrers to other sites. Do not override it in the HTML with `no-referrer`, which makes the form send `Origin: null`. Other responses, including authentication redirects, use `no-referrer`.

The shell discards the open view on submission and lets the browser send a top-level `POST /auth/logout`. Local sign-out invalidates the session and returns 204, leaving the [sign-in prompt](../../docs/design-system.md#sign-out) in place. Hosted sign-out redirects to the platform logout endpoint. Verify sign-out with a new protected request, not just the disappearance of the page.

### UC-004 evidence

The [protected routes](hub/src/postal_hub/uc004/api.py) resolve page IDs in the [input manifest](../../data/synthetic/uc-004/README.md#inputs-and-evaluation). Run the host from the repository root as above; the image uses the same relative input directory. No uploads, file URLs or static document directory. `GET /api/uc-004/cases` and `GET /api/uc-004/cases/{case}/pages/{page}` need no AI service. `GET /api/uc-004/cases/{case}/transcripts` returns the selected pages' original-language text alternatives for assistive technology, independently of any analysis or correction.

Only in an approved environment, supply the document account's HTTPS custom subdomain as `UC004_DOCUMENT_ENDPOINT`. `POST /api/uc-004/analyse` sends original PNGs only, with no automatic retries. The [adapter](hub/src/postal_hub/uc004/documents.py) limits `DefaultAzureCredential` to the Azure CLI locally or the app's system identity in Azure. Missing configuration or service failure returns 503, never simulated success. See the [contract and operating limits](../../docs/implementation/uc-004-import-clarification.md#data-and-contracts). Run the [offline contract tests](hub/tests/test_uc004_api.py) without cloud access.

### UC-004 comparison and drafting

`POST /api/uc-004/review` takes the case, language, Service perspective, analysis revision, a later request revision, `evidenceId` and one `{source, original, correction, confirmed}` entry per field. Use the exact original reading and `null` for no correction. Missing or conflicting fields stay unconfirmed. The [comparison](hub/src/postal_hub/uc004/comparison.py) reconstructs the originals, checks the review and computes the result. A changed reading or evidence ID returns 409: analyse and review again. An invalid correction or field list returns 422. The client must also discard replies to superseded requests; there is no server session for case state.

Only in an approved environment, set `UC004_DRAFT_ENDPOINT` to the Azure OpenAI account's HTTPS endpoint (without the API path) and `UC004_DRAFT_DEPLOYMENT` to the approved regional deployment name. The [wording adapter](hub/src/postal_hub/uc004/drafting.py) uses the same restricted identity and the Azure v1 API. Only a supported ambiguity triggers one request. A refusal, timeout, invalid question or unavailable service leaves the rule result intact, with a non-ready `draftStatus` and no draft. No automatic retry or backup model. The [review tests](hub/tests/test_uc004_review.py) run the SDK against an in-memory transport; they are not live verification.
