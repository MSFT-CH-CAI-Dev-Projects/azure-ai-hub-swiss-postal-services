---
applyTo: "infra/**,azure.yaml"
---

# Azure infrastructure

These rules put HUB-012, HUB-013, HUB-015 and HUB-016 in `docs/hub-requirements.md` and decisions 0001 and 0004–0006 into practice.

- Write infrastructure in Bicep under `infra/`, with `infra/main.bicep` as the entry point. Deploy with the Azure Developer CLI (`azd`) using `azure.yaml` at the repository root.
- Prefer Azure Verified Modules over hand-written resources when a module exists.
- Use Microsoft Entra ID authentication. Set `disableLocalAuth: true` on Azure AI and other services that support it. Grant access with managed identities and least-privilege role assignments, not keys or connection strings.
- Don't hard-code an Azure region. Take the location from a parameter, which `azd` sets from `AZURE_LOCATION`.
- Check the configured location and actual model processing boundary against the hub profile and approved plan. Reject an unapproved alternative region, global or data-zone deployment before provisioning. Never fall back automatically when capacity is unavailable.
- Name resources from a `resourceToken` (for example, `uniqueString(subscription().id, environmentName, location)`) and tag them with `azd-env-name`.
- For every resource group, use `rg-post-hub-` followed by a non-empty environment-derived suffix. Keep the prefix literal and the full name configurable by environment. Check all groups in the deployment preview, including names supplied through `azd` or modules. Reject overrides that break HUB-015 before provisioning.
- Keep parameters non-secret. Put any secret that can't be avoided in Key Vault and reference it rather than passing it as a value.
- Never put subscription IDs, tenant IDs, or user object IDs in Bicep files, parameter files, or `azure.yaml`. Read them from the local `azd` environment, which git ignores.
- Check Bicep resource types and API versions against current documentation (Microsoft Learn MCP or the Bicep schema) rather than relying on memory.
