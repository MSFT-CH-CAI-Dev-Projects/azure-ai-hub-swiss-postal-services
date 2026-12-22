# 0004: One Azure Container App for the first demos

**Status:** Accepted

**Date:** 2026-12-22

**Related:** [HUB-010 to HUB-015](../hub-requirements.md#overview), [0001](0001-bicep-and-azd-for-infrastructure.md), [0003](0003-application-stack.md), [0006](0006-presenter-access.md)

## Context

Presentations may be separated by long idle periods. All screens, documents and APIs need the same access checks. The public repository must not create a public demo.

## Options considered

| Option | Advantages | Disadvantages |
| --- | --- | --- |
| One Azure Container App on a Consumption workload profile | One origin and access boundary; HTTP scaling can start at zero replicas. | Cold starts and one release cycle for both layers. |
| Separate frontend and API hosts | Independent deployments and scaling. | Two access boundaries to configure and test. |
| Always-running Azure App Service plan | Predictable start time. | Ongoing compute allocation between presentations. |

## Decision

Serve the compiled frontend and API from one authenticated Azure Container App. Allow scaling to zero between sessions and load the hub with a Presenter account before a presentation.

## Consequences

- Require the same server-side role check before serving the app, assets, fixtures or API responses. Do not expose an alternate backend origin.
- Keep requests independent of replica memory. A new replica must be able to reconstruct the selected synthetic case from its reference.
- Use Bicep and `azd` with `rg-post-hub-` and an environment-specific suffix. Scaling to zero does not remove registry, monitoring or model costs. Estimate those before provisioning.
- Check cold-start time and interactive voice transport before relying on this host for UC-005. Revisit separate compute if long jobs need it.
- Microsoft Learn checked 22 December 2026: [scaling](https://learn.microsoft.com/en-us/azure/container-apps/scale-app), [authentication](https://learn.microsoft.com/en-us/azure/container-apps/authentication) and [managed identities](https://learn.microsoft.com/en-us/azure/container-apps/managed-identity).
