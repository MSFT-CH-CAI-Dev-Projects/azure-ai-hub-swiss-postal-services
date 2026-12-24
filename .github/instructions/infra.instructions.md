---
applyTo: "infra/**,azure.yaml"
---

# Azure infrastructure

These rules put HUB-012, HUB-013 and HUB-015 to HUB-018 in `docs/hub-requirements.md` and decisions 0001 and 0004–0010 into practice.

- Write infrastructure in Bicep under `infra/`, with `infra/main.bicep` as the entry point. Deploy with the Azure Developer CLI (`azd`) using `azure.yaml` at the repository root.
- Keep the default hub phases free of Azure AI resources and grants. Connect AI only through the explicit [hosted AI option](../../docs/deployment.md#hosted-ai-for-uc-004) (decision 0010): public HTTPS, local keys disabled, and per-account grants only for the Container App's system-assigned identity. Never mix it with trial settings.
- Keep the [isolated trial](../../docs/decisions/0009-isolated-ai-trial.md) explicitly opt-in. Use a fresh group with the shared budget, verified consumption prices, one approved developer and address, and the complete eight-resource ARM preview, not just the `azd` summary. Never provision the app or directory objects for a trial.
- Follow the [trial teardown](../../docs/deployment.md#isolated-uc-004-trial) even on failure. Remove grants before the custom role, the model before the accounts, then the trial budget before the group. Verify the budget separately even if the group is gone. Preserve the existing notification action group.
- Prefer Azure Verified Modules over hand-written resources when a module exists.
- Use Microsoft Entra ID authentication. Set `disableLocalAuth: true` on Azure AI and other services that support it. Grant access with managed identities and least-privilege role assignments, not keys or connection strings.
- Don't hard-code an Azure region. Take the location from a parameter, which `azd` sets from `AZURE_LOCATION`.
- Check the configured location and actual model processing boundary against the hub profile and approved plan. Reject an unapproved alternative region, global or data-zone deployment before provisioning. Never fall back automatically when capacity is unavailable.
- Keep idle cost low and stay under the monthly ceiling in the hub profile (HUB-017). Host with scale to zero, and give every environment a budget notification with an owner-confirmed destination. A budget notification is an alert, not a cap. A resource with fixed or usage-independent cost needs the owner's approval in its plan.
- Don't add diagnostic settings, log exports or analytics destinations (HUB-018). Leave Azure's default platform audit records and owner-accepted, policy-attached resource log exports as provided; never change tenant policy. A monitoring destination is not a processing location (HUB-016).
- Name resources from a `resourceToken` (for example, `uniqueString(subscription().id, environmentName, location)`) and tag them with `azd-env-name`.
- For every resource group, use `rg-post-hub-` followed by a non-empty environment-derived suffix. Keep the prefix literal and the full name configurable by environment. Check all groups in the deployment preview, including names supplied through `azd` or modules. Reject overrides that break HUB-015 before provisioning.
- Keep parameters non-secret. Sign-in uses no client secret, certificate or vault (decision 0008), and a secret must never be added to fix a sign-in failure. If another secret truly can't be avoided, ask the owner first: the demo tenant's policy turns off public access on new Key Vaults.
- Never put subscription IDs, tenant IDs, or user object IDs in Bicep files, parameter files, or `azure.yaml`. Read them from the local `azd` environment, which git ignores.
- Check Bicep resource types and API versions against current documentation (Microsoft Learn MCP or the Bicep schema) rather than relying on memory.
