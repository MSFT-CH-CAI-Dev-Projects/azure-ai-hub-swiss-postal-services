# Azure infrastructure

Every Azure resource group created for the hub must follow [HUB-015](../docs/hub-requirements.md#hub-015-azure-resource-group-names): `rg-post-hub-` plus a non-empty environment-specific suffix. For example, `rg-post-hub-demo1` is a group for environment `demo1`, not a fixed deployment name.

Infrastructure is written in Bicep, with `main.bicep` as the entry point, and deployed with the Azure Developer CLI (`azd`) through `azure.yaml` at the repository root. Keep non-secret deployment parameters here. Document provisioning, configuration, and teardown in [docs](../docs/README.md) once the deployment exists. Do not commit credentials or secrets.
