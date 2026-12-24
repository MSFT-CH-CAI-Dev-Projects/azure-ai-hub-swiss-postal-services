# Implementation plan: UC-004 Import declaration clarification

**Status:** Implemented

**Spec:** [UC-004: Import declaration clarification](../../use-cases/uc-004-import-clarification.md)

**Parent issue:** [#2 Implement UC-004](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/2) · [23 December 2026 handover and next steps](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/2#issuecomment-8000138307)

**Hub requirements:** [HUB-001 through HUB-018](../hub-requirements.md#overview) via the [hub foundation](hub-foundation.md), required before building.

**Decisions:** [0001–0009](../decisions/README.md#decision-log)

## Summary

Give the clearance specialist a side-by-side view of the declaration and invoice. Use document analysis to locate evidence, deterministic checks to decide whether a question is appropriate, and one constrained model call for its wording. Nothing is sent.

## Architecture

```mermaid
flowchart LR
    H["Shared: protected hub"] --> U["New: Service review workspace"]
    U --> B["New: UC-004 FastAPI routes"]
    B --> F["New: packaged synthetic pages"]
    B --> D["New: Document Intelligence"]
    D --> B
    B --> U
    U -->|"Confirmed fields and revision"| R["New: server-side rules"]
    R -->|"Match or manual review"| U
    R -->|"Eligible facts only"| M["New: regional drafting model"]
    M --> V["New: response and revision checks"]
    V --> U
```

The [Service workspace](../../src/frontends/hub/src/pages/uc004/ImportReview.tsx) opens [original page regions](../../src/frontends/hub/src/pages/uc004/Documents.tsx) beside the [rule result and reviewable question](../../src/frontends/hub/src/pages/uc004/ReviewRail.tsx). The rule and response checks are modules in the protected backend, not additional public services. The browser never accesses an Azure AI endpoint. Only server-selected fixture bytes go to document analysis. No upload, remote file URL, live customs connection or messaging tool.

## Azure services

Microsoft Learn and read-only Azure listings checked **22 December 2026**. Switzerland North is the first target. Service listings do not reserve capacity or establish extraction quality. Recheck the intended demo environment before provisioning and stop on any unapproved change of location or processing boundary.

| Service | Purpose | Region and availability | Authentication |
| --- | --- | --- | --- |
| [Foundation host](hub-foundation.md#azure-services) | Serve the new routes and reviewed pages | Switzerland North listed; reuse the shared image and app | Presenter gate and managed identity |
| [Document Intelligence](https://learn.microsoft.com/en-us/python/api/overview/azure/ai-documentintelligence-readme?view=azure-python) | `prebuilt-layout` for the declaration, `prebuilt-invoice` for the invoice; retain page geometry | `FormRecognizer` S0 listed in Switzerland North. Check both models with the actual synthetic pages. | Custom subdomain and Entra token, no local keys |
| [Azure OpenAI in Foundry](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/structured-outputs?view=foundry) | Draft one question with structured output | `OpenAI` S0, `gpt-5.1` version `2025-11-13`, regional `Standard` listed in Switzerland North. Remaining quota observed at review time, not a deployment guarantee. | Entra token, no local keys |

- Use the Python `azure-ai-documentintelligence` client with service version `2024-11-30`, and the `openai` Python client with the Azure v1 Chat Completions interface. Pin compatible SDK versions in the backend lockfile. Use [DefaultAzureCredential](https://learn.microsoft.com/en-us/azure/developer/python/sdk/authentication/credential-chains) with the app identity in Azure or developer sign-in locally.
- The [access module](../../infra/uc-004-access.bicep) defines a [custom role](https://learn.microsoft.com/en-us/azure/templates/microsoft.authorization/roledefinitions) (`2022-04-01`) with only the [document data actions](https://learn.microsoft.com/en-us/azure/role-based-access-control/permissions/ai-machine-learning) `Microsoft.CognitiveServices/accounts/FormRecognizer/documentmodels:analyze/action` and `Microsoft.CognitiveServices/accounts/FormRecognizer/documentmodels/analyzeresults/read`, verified in provider metadata. Its [role assignments](https://learn.microsoft.com/en-us/azure/templates/microsoft.authorization/roleassignments) (`2022-04-01`) grant this role at the document account only and [Cognitive Services OpenAI User](https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles/ai-machine-learning#cognitive-services-openai-user) at the drafting account only.
- The optional [services module](../../infra/uc-004-services.bicep) uses [accounts](https://learn.microsoft.com/en-us/azure/templates/microsoft.cognitiveservices/2026-11-01/accounts) and [deployments](https://learn.microsoft.com/en-us/azure/templates/microsoft.cognitiveservices/2026-11-01/accounts/deployments) `2026-11-01` directly because the Azure Verified Module for accounts (`0.19.3`) predates this API and lacks the stored-completions opt-out. Configure deployment name and capacity per environment, and pass the returned endpoints to the backend. Reject global and data-zone substitutions. Check the [model retirement schedule](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirement-schedule?view=foundry) before each release.

## Data and contracts

**Synthetic fixtures:** The [dataset for cases A–G](../../data/synthetic/uc-004/README.md) separates the original PNGs and [case, page and language manifest](../../data/synthetic/uc-004/inputs/manifest.json) in `inputs/` from the test-only expected fields, locations and outcomes. The [document double](../../src/backends/hub/tests/uc004_analysis.py) uses independently invented readings in SDK objects, not recorded responses. Do not feed expected answers to extraction or drafting. E alone has a deliberately injected, clearly labelled replay of a wrong reading and stale response in the demo.

**API:** All [routes](../../src/backends/hub/src/postal_hub/uc004/api.py) below are relative to `/api/uc-004` and require the foundation's Presenter check. The [document adapter](../../src/backends/hub/src/postal_hub/uc004/documents.py) selects pages by manifest ID, never client paths. [Readings](../../src/backends/hub/src/postal_hub/uc004/evidence.py) include the original text, availability and a polygon in fractions of the original width and height, measured from the top left. `evidenceId` binds review to the source bytes, mapping and original fields, including the replay definition.

| Method and path | Request | Result |
| --- | --- | --- |
| `GET /cases` | None | Localised label keys, case IDs and source page IDs only. |
| `GET /cases/{case}/pages/{page}` and `GET /cases/{case}/transcripts` | Known case and, for an image, page | Original PNG or the case's [original-language text alternatives](../../data/synthetic/uc-004/README.md#inputs-and-evaluation) for the protected viewer. Neither AI readings nor test answers supply the alternative text. |
| `POST /analyse` | Case, language, perspective, request revision | Per-page fields with original text, normalised values or missing state, source polygons and revision. |
| `POST /review` | Same context with a later revision, `analysisRevision`, `evidenceId` and [one review per original field](../../src/backends/README.md#uc-004-comparison-and-drafting) | [Rule result](../../src/backends/hub/src/postal_hub/uc004/comparison.py), source IDs, optional calculation, draft status and [checked wording](../../src/backends/hub/src/postal_hub/uc004/drafting.py) with its own source IDs. Never an external action. |

Example review result excerpt, not a persisted record:

```json
{
  "case": "A",
  "revision": 2,
  "language": "de",
  "perspective": "service",
  "baseline": "pass",
  "outcome": "clarification",
  "draftSources": ["D1.value", "D1.quantity", "F1.unitPrice", "F1.total"],
  "draft": "Beziehen sich die CHF 40 auf ein Heft oder auf beide Hefte zusammen?"
}
```

**Stored data:** Keep case state, edits and review decisions in browser memory only. Cache only unmodified synthetic extraction results in bounded replica memory keyed by page digest, model, service version and mapping version. On a cache miss, including on a fresh replica, reanalyse the packaged image. For E only, apply the same manifest-defined misreading after extraction on both routes, before comparing the original readings. Never change the cached result or original image. On changed evidence (409), reload the original pages and text alternatives before allowing fresh analysis and review. Apply explicit corrections only after that check. Do not accept client-provided eligibility, prompts or final calculations. No document text, drafts, identifiers or raw service responses in logs.

[Document Intelligence](https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/document-intelligence/data-privacy-security) processes in-region and retains input and results for up to 24 hours after completion by default. Check [Foundry data handling](https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/openai/data-privacy?view=foundry), including abuse monitoring. No application persistence does not mean zero provider retention.

## AI design

1. **Read:** Keep the original German and French. Pair declaration labels and values on the same visual row, even across separate text lines or without a detected table. `Wert` is ambiguous, `Gesamtwert` an explicit total and `Versand` shipping. Check named invoice fields against the printed words. When names are missing, locate candidates by the `Quantité`, `Article` and `Prix unitaire` headers and the aligned merchandise row, never by fixed column order. `Amount` alone is not a unit price. Require explicit currency and shipping. Keep each reading's page and polygon. Missing, conflicting or unreadable evidence is unavailable. Evaluate mapping separately from recognition; [language coverage](../../use-cases/uc-004-import-clarification.md#processing) is not an accuracy guarantee.
2. **Review:** The presenter plays the specialist in this simulation. Require confirmation or explicit correction against the original page, including order references even when two readings agree. Preserve the raw reading separately. Calculate in integer minor units, never floating point. Compare a required-fields and invoice-arithmetic baseline with the [full rules](../../use-cases/uc-004-import-clarification.md#processing). Return `match`, `manual_review` or `clarification`. Only the last permits drafting.
3. **Draft:** [Localised prompt v2](../../src/backends/hub/src/postal_hub/uc004/drafting.py) supplies only verified quantities, currency, prices, controlled item labels, allowed source IDs, language and `service` perspective, and gives the exact question form per language with `[D1.value]` as the only slot. No free text, tools or external actions. Check the four references and a narrow question grammar per language against the verified amount and quantity. The grammar also accepts the neutral paraphrases observed live, but can still reject others. Show a reviewable error, never a successful-looking substitute. [Azure v1](https://learn.microsoft.com/en-us/azure/foundry/openai/api-version-lifecycle?view=foundry) and [completion limits](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning?view=foundry) checked 23 December 2026; [offline SDK checks](../../src/backends/hub/tests/test_uc004_review.py) do not establish live model behaviour. Prompt v1 described the question without its form; live French, Italian and English wording then often failed the grammar ([#54](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/54)). On 24 December 2026, prompt v2 returned accepted wording in 28 of 28 live calls across the four languages, including a corrected amount with cents.
4. **Invalidate:** The [browser session](../../src/frontends/hub/src/pages/uc004/useReview.ts) increments the revision before any case, language or field change. Reset the case on case change. A correction clears the affected confirmation, calculation, draft and review. A language change preserves source readings, corrections and confirmations; invalidate only the draft and its review, without rerunning extraction. Discard late responses unless case, revision, language, perspective and evidence ID all match. E replays a delayed copy of the simulated question through this same check without calling the model. Theme changes do not trigger inference. Timeouts and refusals leave the original evidence available for manual review and explicit retry.

## Evaluation

| Case | Expected result | How we check |
| --- | --- | --- |
| A | Baseline passes; only full rules flag unit versus total | Select both source regions, verify 2 × CHF 40 = CHF 80 and one neutral question. Compare with a fixed question template. |
| B | Explicit match despite reordered columns | Both checks pass; no drafting call. |
| C | Missing allocation | No order total attributed to either parcel; request human review. |
| D | Unreadable value | No guessed price, no question. |
| E | Corrected amount with ambiguous label | Delay the simulated response, correct to CHF 80 and verify manual review with no stale draft or approval. |
| F | Currency conflict | Highlight CHF and EUR, no conversion. |
| G | Arithmetic conflict | Show CHF 70 printed versus CHF 80 calculated, no question. |

Automate every outcome and call count with deterministic clients. Verify the reviewed workflow in the same retained environment used for presentations, not another standalone trial. Keep E's injected error distinct from service performance. Record field correctness, evidence alignment, unnecessary drafts and unsupported statements per case, not a production accuracy percentage. An offline response is not evidence of live drafting.

## Work packages

| # | Work package | Done when | Issue |
| --- | --- | --- | --- |
| 1 | Fixtures and reference outcomes | A–G render at readable scale; generation notes, labels, page locations and isolated expected results pass review. | [#9](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/9) |
| 2 | Regional resources and feasibility | After budget approval, verify isolated deployment, identity grants and cleanup. Evaluate A/B invoice fields, CHF spans and declaration polygons, record extraction gaps and withhold drafting on unverified inputs. Stop on access or region failure. Fabricate document doubles from observed structures, never copy raw responses. Live verification after review is mandatory in package 6. | [#10](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/10) |
| 3 | Extraction and evidence API | Protected routes serve only permitted pages. Document adapter, label and header alignment across both layouts, geometry, missing data, E replay after cache eviction and service failures pass contract tests. | [#11](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/11) |
| 4 | Comparison and drafting | Server recomputes baseline and rules, checks revisions and constrains drafting. Tests cover all outcomes, refusals and invalid evidence with no cloud connection. | [#12](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/12) |
| 5 | [Review workspace](../../src/frontends/README.md#uc-004-import-review) | Source navigation, corrections, draft controls, replay labels and reset behaviour work in four languages and both themes; keyboard and visual checks pass. | [#13](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/13) |
| 6 | Verify and release | Verify live A/B extraction after review, a structured German question with source IDs for A and no drafting call for B. Complete the [live access matrix](../deployment.md#live-evidence-required) and the checks below, obtain sign-off, then publish the catalog route and implementation links together in the closing change. | [#14](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/14) |

## Verification

| Acceptance criterion | How we check |
| --- | --- |
| Evidence and abstention | Walk A–D; open highlights at multiple zoom levels. For live A/B compare raw and reviewed order, quantity, unit price, shipping, CHF totals and declaration regions. Verify A's structured Service question in German and each source ID, then B's explicit match with zero model calls. Block release on failure. |
| Stale results and human control | Replay E with delayed responses, edit, reject and accept locally. No external communication. Switch cases mid-request. |
| Incompatible evidence and baseline | Run F and G, then compare baseline and full checks on A and B with the same readings. |
| Perspective, language and notices | Verify Service and the clearance specialist on every screen. Walk all cases in German and French, check labels and A's question in Italian and English, and switch themes mid-review. |
| Protected release | On a candidate revision, verify local and hosted Presenter sign-in and confirm that neither an unassigned user nor a user from another directory can read the demo or its API. Recheck the [deferred hub requirements](hub-foundation.md#verification) with the live model and release candidate before listing it. Post sanitised results and screenshots in the parent issue. |

### Regional feasibility and cost

Checked 23 December 2026. Both S0 account types and the exact `Standard` deployment were listed in Switzerland North. Available quota is not a reservation. [Standard inference](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types?view=foundry) stays in the [Swiss Azure geography](https://learn.microsoft.com/en-us/azure/reliability/regions-list), **not necessarily Switzerland North alone**. The [owner's approval](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/40) covered [one disposable A/B trial](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/10#issuecomment-7992473137), subject to a verified estimate below CHF 1. Any further run requires fresh approval. No global or data-zone fallback.

| Incremental service | Pricing basis for one A/B run |
| --- | --- |
| [Document Intelligence](https://azure.microsoft.com/en-us/pricing/details/document-intelligence/) | Four single-page analyses, two Layout and two Invoice. The [retail API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices) returned CHF 8.356 per 1,000 S0 prebuilt pages, about CHF 0.033 for four, excluding retries and add-ons. Non-USD rates are estimates. |
| [Azure OpenAI](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) | One Standard request for A: allow 4,096 input tokens including the schema, limit output to 512 including reasoning. No request for B. Obtain consumption prices for the exact version's Standard input, cached input and output offers from Azure Cost Management; Global, Data Zone and provisioned rates are not substitutes. |

Include any [shared charges](hub-foundation.md#operating-costs-hub-017) in the same monthly ceiling. Follow the [isolated trial procedure](../deployment.md#isolated-uc-004-trial) through the [deployment entry point](../../infra/main.bicep) and [shared budget](../../infra/budget.bicep). Only `uc-004-trial` or the [hosted AI option](../deployment.md#hosted-ai-for-uc-004) activates the AI modules. The [trial checks](../../infra/uc004_trial.py) verify prices and the full preview. Never deploy a child module directly. The [offline checks](../../infra/test_uc004.py) inspect local snapshots and compiled templates, not deployment or extraction quality.

1. Follow the [approval and budget checks](../deployment.md#before-provisioning). Confirm authority to create and remove both the custom role definition and the account-level assignments: these require separate [write and delete permissions](https://learn.microsoft.com/en-us/azure/role-based-access-control/permissions/management-and-governance#microsoftauthorization) on `Microsoft.Authorization/roleDefinitions` and `Microsoft.Authorization/roleAssignments`. Limit the role's assignable scope to the disposable group.
2. Verify the ARM preview and live resources against the exact region, SKU, version, [network rules](https://learn.microsoft.com/en-us/azure/ai-services/cognitive-services-virtual-networks) and role scopes. Public access is off by default. For the local trial, allow one approved public egress IPv4 address and grant only the approved developer access. No address ranges, service bypasses or group grants. Use `bypass: None` for OpenAI; FormRecognizer rejects that property and does not support the exception. Keep local keys, stored completions and outbound file retrieval disabled. Stop on access or policy failure.
3. Submit the four original A/B PNGs once, with automatic paid retries disabled. Check declaration polygons, French invoice line fields and explicit CHF and shipping spans against the separate test data. Only after confirming A's readings, check a structured, neutral question in German from the Service perspective and its source IDs. Record sanitised results, not raw responses.
4. Remove trial grants before deleting the custom role, and delete the model deployment before the accounts. Remove the trial budget before the disposable group and [verify its absence separately](../deployment.md#isolated-uc-004-trial). Verify removal of all active trial resources and preserve the existing notification action group. [Soft deletion](https://learn.microsoft.com/en-us/azure/ai-services/recover-purge-resources) reserves account names for 48 hours; use a distinct environment name rather than purging them.

### Hosted access and release

The [workspace captures](../design-system.md#uc-004-service-workspace) use synthetic responses. The [document trial](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/10#issuecomment-7992473137) stopped before drafting. The [protected host](../../src/backends/hub/src/postal_hub/host.py) serves only demo pages listed in the [release manifest](../../src/backends/hub/src/postal_hub/releases.json). Deploying a candidate for verification does not approve publication.

The [document adapter](../../src/backends/hub/src/postal_hub/uc004/documents.py) sends packaged PNG bytes directly, so the hub needs no Storage account for these pages. The trial's single developer IP rule cannot serve the [default Container Apps network](https://learn.microsoft.com/en-us/azure/container-apps/networking): outbound addresses can change and the network type is fixed at environment creation.

[Decision 0010](../decisions/0010-retained-ai-access.md) separates Presenter sign-in, direct Azure permissions and policy-managed diagnostics. The [hosted AI option](../deployment.md#hosted-ai-for-uc-004) creates both accounts and the pinned model with public HTTPS, local keys disabled and grants only for the Container App's system-assigned identity. Both accounts and the model deployment are billed per use, with no fixed charge. A preview and metadata reads do not prove that the deployed app can analyse or draft. The [live checks](#verification) remain necessary.

## Risks

French invoice support does not establish Swiss currency handling. A convincing draft can still be wrong. Require linked review and compare with the fixed baseline. If the model adds no value, report that result. Recheck quota, service costs and latency before presentations.

## Open points

The owner accepted [the hosting change](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/50), its inherited access, costs and the tenant-mandated diagnostic destination on 24 December 2026. Recheck effective access and diagnostics after delayed policy actions and before presentations.

The [hub operating limits](../hub-profile.md#operating-limits) apply. Recheck regional capacity and pricing before live tests, validate the minimum document permissions and measure repeat-analysis latency separately from the one-off trial. No expansion to uploads, real documents or customs decisions.
