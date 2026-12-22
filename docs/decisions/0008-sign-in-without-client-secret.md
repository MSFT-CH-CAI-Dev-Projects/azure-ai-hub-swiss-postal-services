# 0008: Sign in without a client secret

**Status:** Accepted

**Date:** 2026-12-22

**Related:** [HUB-011 and HUB-012](../hub-requirements.md#access-and-security), [0006](0006-presenter-access.md), [#23](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/23)

## Context

[Decision 0006](0006-presenter-access.md) left open whether Container Apps authentication needs a confidential credential. The first plan assumed a client secret in Key Vault, rotated by the operator.

The first live bootstrap showed that this cannot work in the managed demo tenant. An Azure Policy modified the new vault and turned public network access off (the activity log shows `policies/modify/action`). The operator could then not write the secret and Container Apps could not read it, short of private networking or bypassing the tenant's guardrail. The owner also prefers no secrets to rotate, and the sibling healthcare hub made the same choice.

The hub only needs to know who signed in and whether they hold the `Presenter` role. It never calls a downstream API on the user's behalf, so it needs no access or refresh tokens.

## Options considered

| Option | Advantages | Disadvantages |
| --- | --- | --- |
| Client secret in Key Vault | Authorization code flow with access and refresh tokens. | Needs a vault, a reader identity and rotation before the secret expires. Blocked by the tenant policy without private networking. |
| Client secret stored as a Container Apps secret | No vault. | The value must be passed at deployment, it still expires, and it is a secret against HUB-012. |
| Private endpoint and virtual network for the vault | Keeps the vault design. | Adds a network, a fixed monthly cost and complexity for tokens the hub does not need. |
| Federated credential from a managed identity | No stored secret. | The Container Apps authentication schema documents only a secret name and certificate settings, so this is unsupported. |
| No client secret (ID-token flow) | Nothing to store, expire or rotate. No vault. The registration already allows it. | Microsoft advises avoiding the implicit flow where a better flow is viable. Only an ID token is returned. |

## Decision

Container Apps authentication runs without a client secret. The registration enables ID-token issuance, keeps access-token issuance off and holds no credential. All HUB-011 controls stay: a single-tenant registration, required user assignment, the individually assigned `Presenter` role, HTTPS only, ingress validation of issuer and audience, and the server-side check on every request.

## Consequences

- Remove the Key Vault, the secret-reading identity, the credential helper, its dependencies and the rotation procedure. Operators no longer track a secret expiry.
- The release gate rejects any configured client secret, certificate or application secret. A secret must not be added to fix a sign-in failure.
- The hosted identity adapter relies on the claims that Container Apps passes from the ID token. Verify live that role, tenant, issuer, audience and user-session evidence arrive for an assigned presenter, and are absent for everyone else. If they do not, revisit this decision rather than weakening the checks.
- Revisit if a use case needs a user-delegated token, or if Container Apps documents managed-identity federation.
- Sources checked 22 December 2026: [Container Apps Entra authentication](https://learn.microsoft.com/en-us/azure/container-apps/authentication-entra) ("When the client secret isn't set, implicit flow is used and only an ID token is returned", with its implicit-flow warning) and the [authentication schema](https://learn.microsoft.com/en-us/azure/templates/microsoft.app/containerapps/authconfigs).
