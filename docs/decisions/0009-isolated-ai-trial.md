# 0009: An isolated AI trial through the shared deployment

**Status:** Accepted

**Date:** 2026-12-23

**Related:** [HUB-013](../hub-requirements.md#hub-013-reproducible-deployment), [0001](0001-bicep-and-azd-for-infrastructure.md), [0005](0005-region.md), [approved change #40](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/40)

## Context

Testing the [UC-004 service contracts](../implementation/uc-004-import-clarification.md#regional-feasibility-and-cost) needs two accounts and temporary developer access. The ordinary bootstrap also creates a registry, hosting environment and directory objects. None of these is needed to read four synthetic pages and ask one question.

## Options considered

| Option | Advantages | Disadvantages |
| --- | --- | --- |
| Bootstrap the hub | Uses the normal deployment | Unnecessary resources, permissions and idle spend |
| Deploy modules separately | Small resource set | Bypasses the common budget and preflight checks |
| Explicit trial phase | Shares the guarded entry point and budget without starting the hub | Must check the selected phase and clean up temporary access |

## Decision

Use a separate, disposable environment and an explicit `uc-004-trial` phase through `azd` and `infra/main.bicep`. Require a fresh group, the shared budget, an approved developer and single address, and a priced, location-checked preview before provisioning.

## Consequences

- Only the [trial procedure](../deployment.md#isolated-uc-004-trial) selects the two AI accounts and temporary permissions. It creates no sign-in registration or listener. Normal phases do not provision these accounts.
- This is not an approval for a second run, a hosted network route, a global deployment or a release. Remove temporary grants and resources even if the trial fails.
- Microsoft Learn checked 23 December 2026: [conditional resources](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/conditional-resource-deployment), [ARM what-if limitations](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-what-if) and [deployment boundaries](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types?view=foundry).
