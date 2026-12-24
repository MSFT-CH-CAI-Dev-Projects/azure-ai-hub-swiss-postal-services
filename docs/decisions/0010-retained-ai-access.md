# 0010: Entra-authenticated public AI endpoints for the retained hub

**Status:** Proposed

**Date:** Pending owner decision

**Related:** [HUB-011 and HUB-012](../hub-requirements.md#access-and-security), [HUB-013 and HUB-015 to HUB-017](../hub-requirements.md#azure-and-operations), [HUB-018](../hub-requirements.md#hub-018-minimal-usage-data), [0009](0009-isolated-ai-trial.md), [change request #50](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/50)

## Context

[UC-004](../implementation/uc-004-import-clarification.md#hosted-access-and-release) needs the protected backend to call Document Intelligence and Azure OpenAI from the same environment used for verification and presentations. The [isolated trial](0009-isolated-ai-trial.md) grants temporary access to one developer at one address. That is not a route for a Container App with changing outbound addresses.

## Options considered

| Option | Advantages | Disadvantages |
| --- | --- | --- |
| Public HTTPS with Microsoft Entra authorisation | Keeps the default Container Apps network and adds no fixed networking resources. | Other callers with [inherited service permissions](https://learn.microsoft.com/en-us/azure/role-based-access-control/scope-overview) can use the paid endpoints directly. |
| Private endpoints for both AI accounts | Restricts where even authorised callers can connect from. | Requires a [custom network at environment creation](https://learn.microsoft.com/en-us/azure/container-apps/networking), private DNS and additional fixed charges. Does not change inherited roles or tenant diagnostics. |

## Decision

Propose an explicit hosted option through [Bicep and `azd`](0001-bicep-and-azd-for-infrastructure.md) using public HTTPS with [local keys disabled](https://learn.microsoft.com/en-us/azure/ai-services/disable-local-auth). Only proceed if the owner accepts the effective service access and the separately reviewed diagnostic destinations and retention.

## Consequences

- **Hub access:** Keep [individual Presenter sign-in](0006-presenter-access.md) and the [staged authentication check](../../infra/check-auth.bicep). The browser never calls Azure AI. The backend sends packaged synthetic pages directly; no application Storage account is needed.
- **Service access:** Give only the Container App's [system-assigned identity](https://learn.microsoft.com/en-us/azure/container-apps/managed-identity) the [account-level grants](../../infra/uc-004-access.bicep): analysis and result retrieval on the document account, Cognitive Services OpenAI User on the drafting account. Do not assign either role to presenters or the registry pull identity. Check inherited permissions separately: hub sign-in neither grants nor limits direct Azure access.
- **Processing:** Keep document analysis in the [preferred region](../hub-profile.md#identity) and [regional `Standard` inference](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types?view=foundry) within the Swiss geography. Do not enable stored completions, content logging, analytics or diagnostic exports in the hub.
- **Diagnostics:** A policy-created [resource log export](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings) is not a default activity log. Check the categories, [caller and request fields](https://learn.microsoft.com/en-us/azure/foundry/how-to/diagnostic-logging), destination region and [table retention](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/data-retention-configure) privately before provisioning. Category names alone neither prove nor rule out payload capture. Stop for any unapproved boundary or content logging; do not modify tenant policy.
- **Cost:** Scale to zero. The Basic registry's [indicative rate](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices) of CHF 0.1392 per day is about CHF 4 to 5 per month before usage. Keep the [group budget and notifications](../implementation/hub-foundation.md#operating-costs-hub-017). Include [monitoring charges](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/cost-logs) outside that group in the hub estimate; the budget does not cover them or cap spending.
- **Verification:** Keep the default foundation AI-free and the trial isolated. Check the full preview, then read back networking, identity grants, model, diagnostics and budget immediately, after [delayed policy actions](https://learn.microsoft.com/en-us/azure/governance/policy/concepts/effect-deploy-if-not-exists) and before presentations. Stop on drift. Verify and recover in place; candidate access is not approval to publish.

Microsoft Learn references and the regional Basic registry retail rate checked 24 December 2026.
