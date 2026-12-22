# 0006: Single-tenant Microsoft Entra sign-in with individual Presenter assignments

**Status:** Accepted

**Date:** 2026-12-22

**Related:** [HUB-011 and HUB-012](../hub-requirements.md#access-and-security), [hub profile](../hub-profile.md#access-and-work-tracking), [0004](0004-hosting.md)

## Context

Only individually onboarded presenters in the demo tenant may use the hub. Authentication alone does not establish that a signed-in user is a presenter. Operations and Service are simulated perspectives, not permissions.

## Options considered

| Option | Advantages | Disadvantages |
| --- | --- | --- |
| Container Apps authentication plus application role enforcement | A common sign-in boundary for pages and the API. | Requires testing how the trusted identity and role reach the application. |
| Application-managed Microsoft Entra sign-in | Same identity middleware locally and in Azure. | The application owns more session and callback handling. |

## Decision

Use a single-tenant Microsoft Entra registration, require user assignment and assign the `Presenter` app role directly to individual users. Require authentication at ingress and enforce that role on the server for every hub page, asset and API.

## Consequences

- Confirm registration permissions and approval with the demo tenant administrator before deployment. Keep environment identifiers only in the ignored `azd` environment. Use a Key Vault reference if the sign-in flow requires a confidential credential.
- Accept only verified user identities for the intended issuer and application. Deny access if trusted identity or role information is absent. A browser-provided role or perspective is not evidence of access. No anonymous local mode.
- Verify access for an assigned presenter and rejection of anonymous, unassigned, wrong-tenant and application-only requests, including direct API and fixture access. Protect state-changing requests against cross-site submission.
- Keep service access separate: managed identity in Azure, developer sign-in locally. Neither grants Presenter rights.
- Microsoft Learn checked 22 December 2026: [Entra integration](https://learn.microsoft.com/en-us/azure/container-apps/authentication-entra), [app roles](https://learn.microsoft.com/en-us/entra/identity-platform/howto-add-app-roles-in-apps), [enterprise application access](https://learn.microsoft.com/en-us/entra/identity/enterprise-apps/what-is-access-management) and [Key Vault references](https://learn.microsoft.com/en-us/azure/container-apps/manage-secrets).
