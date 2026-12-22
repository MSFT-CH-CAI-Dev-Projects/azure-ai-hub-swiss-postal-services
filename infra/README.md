# Azure infrastructure

Every Azure resource group created for the hub must follow [HUB-015](../docs/hub-requirements.md#hub-015-azure-resource-group-names): `rg-post-hub-` plus a non-empty environment-specific suffix. For example, `rg-post-hub-demo1` is a group for environment `demo1`, not a fixed deployment name.

Use the [operator runbook](../docs/deployment.md) for prerequisites, gates, identity rehearsal and teardown. The subscription entry point [main.bicep](main.bicep) is driven by [azure.yaml](../azure.yaml). Do not deploy a module directly or bypass the preprovision hook.

## Offline checks

From `infra/` with Bicep CLI 0.50.24 on `PATH`, Python 3.12 and uv 0.12.22:

```sh
bicep build main.bicep --stdout >/dev/null
bicep lint main.bicep --no-restore
uv run --locked ruff format --check .
uv run --locked ruff check .
uv run --locked pytest -q
```

The compiler restores pinned modules and the Microsoft Graph extension from Microsoft's public registry. No Azure account is needed. The tests inspect emitted ARM, exercise invalid configuration and previews, and substitute synthetic vault and directory responses. CI also builds the [host image](../src/backends/hub/Dockerfile) and checks startup without network access. These checks are not evidence of a live deployment.
