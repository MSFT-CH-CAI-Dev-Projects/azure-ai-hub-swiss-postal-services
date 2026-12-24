# Implementation plan: Hub foundation

**Status:** Implemented

**Spec:** [Hub requirements](../hub-requirements.md) and [profile](../hub-profile.md)

**Parent issue:** [#1 Hub foundation](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/1) · [Verification](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/1#issuecomment-7987914638) · [Sign-off and HUB-012 evidence](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/1#issuecomment-7988430085)

**Hub requirements:** [HUB-001 through HUB-018](../hub-requirements.md#overview). The foundation provides the common controls. Live AI verification belongs to the first demo.

**Decisions:** [0001–0009](../decisions/README.md#decision-log)

## Summary

The presenter-only application combines a [shared landing page](../../src/frontends/README.md), language and theme controls, a [protected API](../../src/backends/README.md) and [repeatable Azure deployment](../../infra/README.md). The catalog lists only verified demos. The foundation needs no AI resources.

## Architecture

```mermaid
flowchart LR
    P["Presenter"] --> G["New: Container Apps authentication"]
    G <--> E["Existing: demo tenant, new app registration"]
    G --> R["New: FastAPI Presenter check"]
    R --> U["New: compiled React hub"]
    R --> A["New: same-origin catalog API"] --> C["New: packaged release manifest"]
    I["New: private registry"] --> H["New: Container App revision"]
    H --> R
```

One image serves the frontend and API. Use a single-tenant registration, require assignment and grant `Presenter` to individual people only. Restrict issuer and audience at ingress. Require the validated user identity and role before serving any page, document, static file or API. Only trust identity metadata supplied by the configured authentication layer, never browser claims. No alternate backend listener or unauthenticated startup window. Use transport-level health probes, not an anonymous application route.

Use one authorisation policy with two trusted inputs: [Container Apps user claims](https://learn.microsoft.com/en-us/azure/container-apps/authentication#access-user-claims-in-application-code) in Azure and the verified result of an [MSAL Python](https://learn.microsoft.com/en-us/entra/msal/python/getting-started/acquiring-tokens) interactive user flow with a registered loopback redirect locally. Local requests must never accept identity headers. Test both adapters against the same user and role matrix; verify the actual role mapping at ingress before releasing the shell. Do not serve Vite directly. Test substitutes belong to isolated tests, not a runtime switch. Reject cross-site mutations and clear the open case on logout.

## Azure services

Microsoft Learn and read-only Azure provider metadata checked **22 December 2026**. The regional checks establish advertised support, not successful deployment. Resolve the location from `AZURE_LOCATION` and compare with [0005](../decisions/0005-region.md).

| Service | Purpose | Region and availability | Authentication |
| --- | --- | --- | --- |
| [Container Apps](https://learn.microsoft.com/en-us/azure/container-apps/scale-app) | One HTTP-scaled app, minimum zero replicas, warm up before presenting | App and environment listed in Switzerland North | [Entra ingress](https://learn.microsoft.com/en-us/azure/container-apps/authentication-entra) with no client secret, plus [server-side role checks](https://learn.microsoft.com/en-us/entra/identity-platform/howto-add-app-roles-in-apps) |
| [Container Registry](https://learn.microsoft.com/en-us/azure/container-apps/managed-identity-image-pull) | Store the release image by digest | Switzerland North listed | Admin disabled; dedicated user-assigned identity for image pulls only |
| [Managed identities](https://learn.microsoft.com/en-us/azure/container-apps/managed-identity) | Separate image pull and application service permissions | User-assigned identity listed in Switzerland North | App's system identity for downstream inference when enabled |
| [Microsoft Entra ID](https://learn.microsoft.com/en-us/entra/identity/enterprise-apps/what-is-access-management) | Sign-in and individual assignments | Tenant service, not a regional workload | Directory administrator approves registration; keep identifiers out of public artefacts |

Stable Bicep references checked on the same date: [resource groups](https://learn.microsoft.com/en-us/azure/templates/microsoft.resources/resourcegroups) `2025-04-01`; [environment](https://learn.microsoft.com/en-us/azure/templates/microsoft.app/managedenvironments), [app](https://learn.microsoft.com/en-us/azure/templates/microsoft.app/containerapps) and [auth configuration](https://learn.microsoft.com/en-us/azure/templates/microsoft.app/containerapps/authconfigs) `2026-07-01`; [registry](https://learn.microsoft.com/en-us/azure/templates/microsoft.containerregistry/registries) `2026-11-01`; [identity](https://learn.microsoft.com/en-us/azure/templates/microsoft.managedidentity/userassignedidentities) `2024-11-30`; [role assignments](https://learn.microsoft.com/en-us/azure/templates/microsoft.authorization/roleassignments) `2022-04-01`. Prefer verified modules and check the emitted schemas at build time.

Provision with [Bicep and `azd`](../../infra/README.md): validate configuration, create registry and pull identity, publish the image, then deploy the protected revision. If authentication configuration is incomplete, serve no hub content. Preview all groups and reject anything outside `rg-post-hub-` plus a non-empty environment suffix. The [operator runbook](../deployment.md) covers the approval gates, identity rehearsal and cleanup.

Additional references checked 22 December 2026: declare the [application](https://learn.microsoft.com/en-us/graph/templates/bicep/reference/applications?view=graph-bicep-1.0), redirect addresses, user-only role and [assignment-required service principal](https://learn.microsoft.com/en-us/graph/templates/bicep/reference/serviceprincipals?view=graph-bicep-1.0) via Microsoft Graph Bicep. Directory permissions are prerequisites, not portal setup per deployment. Sign-in uses the ID-token flow without a client secret ([decision 0008](../decisions/0008-sign-in-without-client-secret.md)). Keep individual onboarding manual and outside CI.

The [protected host and run instructions](../../src/backends/README.md#protected-host) define the configuration and identity contract. Check the [MSAL code flow](https://learn.microsoft.com/en-us/python/api/msal/msal.application.clientapplication), [token claims](https://learn.microsoft.com/en-us/entra/identity-platform/id-token-claims-reference) and [optional user token type](https://learn.microsoft.com/en-us/entra/identity-platform/optional-claims-reference) against the live registration before release (documentation checked 22 December 2026).

## Data and contracts

- **Synthetic fixtures:** The [shared example and generation note](../../data/synthetic/shared/README.md) supply the [isolated component tests](../../src/frontends/hub/tests/review.test.tsx) with two perspectives, source-linked drafts and a missing-evidence variant. Never publish a test route. The [image build](../../infra/README.md#combined-host-image) includes only the original [UC-004 inputs](uc-004-import-clarification.md#data-and-contracts) outside the static tree, not the test data.
- **API:** `GET /api/catalog` returns `{ "demos": [] }` initially. Released entries contain a stable use case ID, localised title key, same-origin route and supported perspective IDs. Build the manifest from explicitly released demos; verify each entry against the catalog. No customer, tenant or presenter identifiers.
- **Stored data:** Language, theme and open review stay in browser memory for the session, not a replica. Do not cache protected responses publicly. No saved interactions, analytics or content logging. Check platform diagnostic settings separately.

## AI design

No model calls in the foundation. Define shared types for language, perspective, reviewing role, review status, source references and unavailable evidence. Demo pages supply the current perspective to the [shared header](../design-system.md#perspective-and-review-component-captures). Require later demos to validate these server-side. Keep generated text visually separate from rules and allow review, edit, accept and reject. A missing source cannot silently become a supported finding.

## Evaluation

| Case | Expected result | How we check |
| --- | --- | --- |
| Empty and populated test manifests | No fake live demos; released entries open the right route | Component and contract tests with a test-only manifest |
| Review in progress | Theme changes preserve drafts; switching perspective keeps the case and language but updates role and evidence | Keyboard test across both themes and all four languages |
| No permission | Neither hub content nor fixture bytes returned | Check anonymous, unassigned, wrong-tenant and app-only requests separately from an assigned presenter |

## Work packages

| # | Work package | Done when | Issue |
| --- | --- | --- | --- |
| 1 | Toolchains and pull request checks | Locked frontend and backend builds, lint, type checks, tests and contract generation run on GitHub-hosted runners with read-only permissions and no Azure access. | [#3](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/3) |
| 2 | Protected host and release catalog | Server checks precede all routes, both identity adapters pass contract and denial tests, and missing configuration fails closed. | [#4](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/4) |
| 3 | Azure deployment and identity rehearsal | Bicep and `azd` automate registration, budget notification, protected deployment and teardown. CI compiles and lints templates and rejects bad group names and locations. Verify hosted Presenter access and anonymous denial live. Keep both identity adapters' allow and deny tests in CI. | [#5](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/5) |
| 4 | Shell and design system | Shared tokens documented in `docs/design-system.md`, landing and empty state, translated labels, language and theme controls, notices and Swiss formatting pass keyboard and visual review. | [#6](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/6) |
| 5 | Perspective and review components | Single indicator or switch, linked evidence, loading, error, missing and review states pass synthetic tests; no test routes in the build. | [#7](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/7) |
| 6 | Verification and handover | Run the checks below, document build, run, test and recovery commands, post sanitised evidence to the parent issue and request sign-off. | [#8](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/8) |

## Verification

For package 1, run the [backend](../../src/backends/README.md#shared-hub-toolchain) and [frontend](../../src/frontends/README.md#shared-hub-toolchain) commands from the repository checkout. The [pull request workflow](../../.github/workflows/checks.yml) also rejects stale generated types. These checks require neither an Azure account nor a running hub.

| Acceptance criterion | How we check |
| --- | --- |
| HUB-001–004 | Inspect generation notes, notices, labels, reviewer actions and source navigation in isolated tests. Defer claims about real AI results until UC-004 verification. |
| HUB-005–006, HUB-009 | Exercise German by default, French, Italian and English with the same case. Check dates, times, amounts, perspective labels, icons and role changes. |
| HUB-007–008, HUB-014 | Inspect both themes at representative laptop widths of 1280 and 1440 CSS pixels, contrast, focus, keyboard, browser zoom/reflow, reduced motion, long labels and automated accessibility results. Verify no state loss or extra network calls on a theme change. Mobile and tablet widths are out of scope. |
| HUB-010–011 | Check the protected empty catalog, sign-out, cold start and direct page, asset and API access. Follow the [live rehearsal schedule](../deployment.md#live-evidence-required) for local sign-in and account checks on the first demo. |
| HUB-012–013, HUB-015–017 | Review generated deployment and permissions. From clean configuration deploy, repeat without unintended changes, check a second environment name, verify region, group names, budget and recipients, scale to zero when idle and the measured warm-up, then tear down the disposable environment. |
| HUB-018 | Review log statements and diagnostic settings in the preview, then run a presenter session and confirm that no content, claims or user identifiers appear in application output. |

Foundation sign-off covers HUB-007–009, HUB-012–015 and HUB-017. HUB-001–006, HUB-010–011, HUB-016 and HUB-018 remain Agreed until a real demo verifies the end-to-end data, AI, language, perspective, access, release, processing and logging paths. Verify those in [UC-004 release verification](uc-004-import-clarification.md#verification), with the multi-perspective switch tested separately in the shared component suite.

### Operating costs (HUB-017)

Check current rates against the [hub-wide ceiling](../hub-profile.md#operating-limits) before provisioning. The [group budget](https://learn.microsoft.com/en-us/azure/templates/microsoft.consumption/2024-08-01/budgets) (`2024-08-01`) notifies Owners and the approved action group when actual spend reaches 80% and 100% of the budget. It neither stops spending nor covers other groups. Include all environments and shared charges in the estimate.

The [AI-only trial](../deployment.md#isolated-uc-004-trial) shares the [entry point](../../infra/main.bicep) and [budget](../../infra/budget.bicep), not the application environment. It skips hosting, registry and directory resources. See the [offline phase checks](../../infra/test_trial.py) for [change #40](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/40) and the separate [UC-004 trial costs](uc-004-import-clarification.md#regional-feasibility-and-cost).

| Resource | Pricing basis checked 23 December 2026 |
| --- | --- |
| [Container Apps Consumption](https://learn.microsoft.com/en-us/azure/container-apps/billing) | Allocated vCPU-seconds, GiB-seconds and HTTP requests. Zero replicas means no replica compute charge. |
| [Basic Container Registry and builds](https://azure.microsoft.com/en-us/pricing/details/container-registry/) | Daily registry charge even when the app is idle, GB-days above the 10 GB storage allowance, build CPU-seconds and applicable network transfer. |
| [Existing Monitor action group](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/cost-usage) | Notification type and volume. The hub adds no log workspace or diagnostic export. A policy-attached export bills to the tenant's workspace, outside the group budget. |
| [Hosted AI for UC-004](../deployment.md#hosted-ai-for-uc-004) | Document Intelligence pages and Azure OpenAI tokens per use, with no fixed charge. See the [UC-004 pricing basis](uc-004-import-clarification.md#regional-feasibility-and-cost). |

## Risks

Cold starts can disrupt a presentation. In the live rehearsal (22 December 2026), the app scaled to zero after about 5 minutes idle, and the first request after that took about 30 seconds against about 0.1 seconds when warm. Open the hub about a minute before presenting. Rehearse with a signed-in presenter and measure the first load of the real workspace. Idle hosting does not eliminate registry or other resource costs. If the trusted role is unavailable, block access and resolve the integration rather than bypassing it.

## Open points

The operating limits and laptop presentation target are decided (HUB-007, HUB-017, HUB-018). Record individual live verification outcomes and any unfinished work in the foundation issue, not here.
