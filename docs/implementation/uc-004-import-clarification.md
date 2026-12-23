# Implementation plan: UC-004 Import declaration clarification

**Status:** Approved

**Spec:** [UC-004: Import declaration clarification](../../use-cases/uc-004-import-clarification.md)

**Parent issue:** [#2 Implement UC-004](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/2)

**Hub requirements:** [HUB-001 through HUB-018](../hub-requirements.md#overview) via the [hub foundation](hub-foundation.md), required before building.

**Decisions:** [0001–0008](../decisions/README.md#decision-log)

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

The rule and response checks are modules in the protected backend, not additional public services. The browser never accesses an Azure AI endpoint. Only server-selected fixture bytes go to document analysis. No upload, remote file URL, live customs connection or messaging tool.

## Azure services

Microsoft Learn and read-only Azure listings checked **22 December 2026**. Switzerland North is the first target. Service listings do not reserve capacity or establish extraction quality. Recheck the intended demo environment before provisioning and stop on any unapproved change of location or processing boundary.

| Service | Purpose | Region and availability | Authentication |
| --- | --- | --- | --- |
| [Foundation host](hub-foundation.md#azure-services) | Serve the new routes and reviewed pages | Switzerland North listed; reuse the shared image and app | Presenter gate and managed identity |
| [Document Intelligence](https://learn.microsoft.com/en-us/python/api/overview/azure/ai-documentintelligence-readme?view=azure-python) | `prebuilt-layout` for the declaration, `prebuilt-invoice` for the invoice; retain page geometry | `FormRecognizer` S0 listed in Switzerland North. Check both models with the actual synthetic pages. | Custom subdomain and Entra token, no local keys |
| [Azure OpenAI in Foundry](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/structured-outputs?view=foundry) | Draft one question with structured output | `OpenAI` S0, `gpt-5.1` version `2025-11-13`, regional `Standard` listed in Switzerland North. Remaining quota observed at review time, not a deployment guarantee. | Entra token, no local keys |

- Use the Python `azure-ai-documentintelligence` client with service version `2024-11-30`, and the `openai` Python client with the Azure v1 Chat Completions interface. Pin compatible SDK versions in the backend lockfile. Use [DefaultAzureCredential](https://learn.microsoft.com/en-us/azure/developer/python/sdk/authentication/credential-chains) with the app identity in Azure or developer sign-in locally.
- Define a [custom role](https://learn.microsoft.com/en-us/azure/templates/microsoft.authorization/roledefinitions) (`2022-04-01`) with only the [document data actions](https://learn.microsoft.com/en-us/azure/role-based-access-control/permissions/ai-machine-learning) `Microsoft.CognitiveServices/accounts/FormRecognizer/documentmodels:analyze/action` and `Microsoft.CognitiveServices/accounts/FormRecognizer/documentmodels/analyzeresults/read`, verified in provider metadata. Assign at the document account only. Grant [Cognitive Services OpenAI User](https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles/ai-machine-learning) at the drafting account only.
- Add optional modules to the existing environment for [accounts](https://learn.microsoft.com/en-us/azure/templates/microsoft.cognitiveservices/accounts) and [deployments](https://learn.microsoft.com/en-us/azure/templates/microsoft.cognitiveservices/accounts/deployments) `2026-11-01` and [role assignments](https://learn.microsoft.com/en-us/azure/templates/microsoft.authorization/roleassignments) `2022-04-01`. Disable local authentication. Configure endpoints, deployment name and capacity per environment. Reject global and data-zone substitutions. Check the [model lifecycle](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirements?view=foundry) before each release.

## Data and contracts

**Synthetic fixtures:** Prepare [cases A–G](../../use-cases/uc-004-import-clarification.md#synthetic-data-to-prepare) under `data/synthetic/uc-004/`. Include original page images, a manifest of permitted page IDs and languages, a generation README and separate expected fields, locations and outcomes for tests. Do not feed expected answers to extraction or drafting. E alone has a deliberately injected, clearly labelled replay of a wrong reading and stale response.

**API:** All paths below are relative to `/api/uc-004`. All require the foundation's Presenter check. Validate case and page IDs against the packaged manifest, never filesystem paths supplied by the client.

| Method and path | Request | Result |
| --- | --- | --- |
| `GET /cases` | None | Localised label keys, case IDs and source page IDs only. |
| `GET /cases/{case}/pages/{page}` | Known case and page | Original image for the protected evidence viewer. |
| `POST /analyse` | Case, language, perspective, request revision | Per-page fields with original text, normalised values or missing state, source polygons and revision. |
| `POST /review` | Same context, confirmed field readings and explicit corrections with source references | Baseline checks, outcome, reason codes, evidence links and optional draft. Never an external action. |

Example review result excerpt, not a persisted record:

```json
{
  "case": "A",
  "revision": 2,
  "language": "de",
  "perspective": "service",
  "baseline": "pass",
  "outcome": "clarification",
  "sources": ["D1.value", "D1.quantity", "F1.unitPrice", "F1.total"],
  "draft": "Beziehen sich die CHF 40 auf ein Heft oder auf beide Hefte zusammen?"
}
```

**Stored data:** Keep case state, edits and review decisions in browser memory only. Cache only unmodified synthetic extraction results in bounded replica memory keyed by page digest, model, service version and mapping version. On a cache miss, including on a fresh replica, reanalyse the packaged image. For E only, apply the same manifest-defined misreading after extraction on both routes, before comparing the original readings. Never change the cached result or original image. A changed source or unexpected reading requires fresh review. Apply explicit corrections only after that check. Do not accept client-provided eligibility, prompts or final calculations. No document text, drafts, identifiers or raw service responses in logs.

[Document Intelligence](https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/document-intelligence/data-privacy-security) processes in-region and retains input and results for up to 24 hours after completion by default. Check [Foundry data handling](https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/openai/data-privacy?view=foundry), including abuse monitoring. No application persistence does not mean zero provider retention.

## AI design

1. **Read:** Pass the original German and French pages without translating them. Use a versioned vocabulary for declaration labels: `Wert` is ambiguous, `Gesamtwert` an explicit total and `Versand` shipping. Pair each label with its adjacent value on the same line, and read item quantity from the item line. Use the invoice model's named fields and line items rather than column positions; verify currency and shipping against printed spans. Store page and polygon per field. Missing, conflicting or unreadable spans are unavailable. Never infer CHF from language. Evaluate label mapping separately from recognition against each case's expected evidence. [Language coverage](../../use-cases/uc-004-import-clarification.md#processing) is not a Swiss accuracy guarantee.
2. **Review:** The specialist checks or corrects readings against the original page. Preserve the raw reading separately. Calculate in integer minor units, never floating point. Compare a required-fields and invoice-arithmetic baseline with the [full rules](../../use-cases/uc-004-import-clarification.md#processing). Return `match`, `manual_review` or `clarification`. Only the last permits drafting.
3. **Draft:** Store a versioned prompt with the backend module. Supply only verified quantities, currency, prices, controlled item labels, allowed source IDs, language and `service` perspective. Treat document text as data, never instructions. No tools or external actions. Request a short neutral question and evidence IDs. Reject unsupported numbers, unknown references, missing evidence, incorrect language or a decision rather than a question. Show a reviewable error instead of substituting a successful-looking template.
4. **Invalidate:** Increment the revision before any case, language or field change. Reset the case on case change. A correction clears the affected confirmation, calculation, draft and review. A language change preserves source readings, corrections and confirmations; invalidate only the draft and its review, without rerunning extraction. Discard late responses unless case, revision, language and perspective all match. Theme changes do not trigger inference. Timeouts and refusals leave the original evidence available for manual review and explicit retry.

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

Automate every outcome and call count with deterministic clients. Separately run the real services on synthetic inputs in the authorised environment. Keep E's injected error distinct from service performance. Record field correctness, evidence alignment, unnecessary drafts and unsupported statements per case, not a production accuracy percentage.

## Work packages

| # | Work package | Done when | Issue |
| --- | --- | --- | --- |
| 1 | Fixtures and reference outcomes | A–G render at readable scale; generation notes, labels, page locations and isolated expected results pass review. | [#9](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/9) |
| 2 | Regional resources and feasibility | After budget approval, deploy optional modules and identity grants in an authorised environment. Verify A and B's French invoice fields, CHF spans, declaration polygons and a structured question for A. Stop on access or region failure. Fabricate deterministic doubles from the observed schema, never copy raw responses. | [#10](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/10) |
| 3 | Extraction and evidence API | Protected routes serve only permitted pages. Document adapter, geometry conversion, missing data, E replay after cache eviction and service failures pass contract tests. | [#11](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/11) |
| 4 | Comparison and drafting | Server recomputes baseline and rules, checks revisions and constrains drafting. Tests cover all outcomes, refusals and invalid evidence with no cloud connection. | [#12](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/12) |
| 5 | Review workspace | Source navigation, corrections, draft controls, replay labels and reset behaviour work in four languages and both themes; keyboard and visual checks pass. | [#13](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/13) |
| 6 | Verify and release | Complete the [live access matrix](../deployment.md#live-evidence-required) and the checks below, obtain sign-off, then publish the catalog route and implementation links together in the closing change. | [#14](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/14) |

## Verification

| Acceptance criterion | How we check |
| --- | --- |
| Evidence and abstention | Walk A–D; open highlights at multiple zoom levels. Compare extraction, reviewed readings and calculated results. Inspect the no-draft path. |
| Stale results and human control | Replay E with delayed responses, edit, reject and accept locally. No external communication. Switch cases mid-request. |
| Incompatible evidence and baseline | Run F and G, then compare baseline and full checks on A and B with the same readings. |
| Perspective, language and notices | Verify Service and the clearance specialist on every screen. Walk all cases in German and French, check labels and A's question in Italian and English, and switch themes mid-review. |
| Protected release | On a candidate revision, verify local and hosted Presenter sign-in and confirm that neither an unassigned user nor a user from another directory can read the demo or its API. Recheck the [deferred hub requirements](hub-foundation.md#verification) with the live model and release candidate before listing it. Post sanitised results and screenshots in the parent issue. |

## Risks

French invoice support does not establish Swiss currency handling. A convincing draft can still be wrong. Require linked review and compare with the fixed baseline. If the model adds no value, report that result. Recheck quota, service costs and latency before presentations.

## Open points

Confirm a spending limit and diagnostic settings with the foundation before provisioning. Measure repeat-analysis latency, validate the minimum document permissions and recheck available regional capacity before live tests. No expansion to uploads, real documents or customs decisions.
