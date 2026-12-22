# 0005: Switzerland North first, explicit processing boundaries

**Status:** Accepted

**Date:** 2026-12-22

**Related:** [HUB-001, HUB-012 and HUB-013](../hub-requirements.md#overview), [HUB-016](../hub-requirements.md#hub-016-processing-locations), [0001](0001-bicep-and-azd-for-infrastructure.md)

## Context

The audience is Swiss. That alone does not establish a legal residency requirement. The location of an Azure resource also does not establish where every model request is processed.

## Options considered

| Option | Advantages | Disadvantages |
| --- | --- | --- |
| Switzerland North first, review exceptions | A consistent starting point and explicit checks for each service and deployment type. | Some models or quotas may be unavailable. |
| Select any available deployment per demo | Access to a wider range of models. | Harder to explain processing locations and cross-region traffic. |

## Decision

Evaluate Switzerland North first for hosting, document processing and regional inference. If unavailable, stop for an explicit decision on an alternative model, deployment type or location rather than silently switching to global inference.

## Consequences

- Supply location through the environment, never a hard-coded Bicep default. This decision is not a guarantee of Swiss-only processing.
- Before approval of each plan, check the exact service, model version, deployment type, processing geography and available quota. For [UC-004](../../use-cases/uc-004-import-clarification.md), check document analysis and drafting separately.
- Microsoft Learn checked 22 December 2026: [Azure regions](https://learn.microsoft.com/en-us/azure/reliability/regions-list) lists Switzerland North in Zurich. [Foundry deployment types](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types?view=foundry) distinguishes regional, data-zone and global processing. These references do not establish capacity in a particular subscription.
