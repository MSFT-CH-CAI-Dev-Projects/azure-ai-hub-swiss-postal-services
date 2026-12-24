# Azure infrastructure

Every Azure resource group created for the hub must follow [HUB-015](../docs/hub-requirements.md#hub-015-azure-resource-group-names): `rg-post-hub-` plus a non-empty environment-specific suffix. For example, `rg-post-hub-demo1` is a group for environment `demo1`, not a fixed deployment name.

Use the [operator runbook](../docs/deployment.md) for prerequisites, gates, identity rehearsal and teardown. The subscription entry point [main.bicep](main.bicep) is driven by [azure.yaml](../azure.yaml). Do not deploy a module directly or bypass the preprovision hook.

`bootstrap`, `stage` and `release` deploy no AI services unless the environment sets the [hosted AI option](../docs/deployment.md#hosted-ai-for-uc-004). Its [preflight](uc004_hosted.py) allows exactly the two UC-004 accounts and the pinned model, and on release the two grants for the app's system-assigned identity. The [separately approved UC-004 trial](../docs/deployment.md#isolated-uc-004-trial) shares only the group pattern and [budget](budget.bicep). Its [preflight](uc004_trial.py) checks prices, capacity and the expected create-only preview; the operator must verify live settings and remove the disposable resources.

## Offline checks

From `infra/` with Bicep CLI 0.50.24 on `PATH`, Python 3.12 and uv 0.12.22:

```sh
bicep build main.bicep --stdout >/dev/null
bicep lint main.bicep --no-restore
uv run --locked ruff format --check .
uv run --locked ruff check .
uv run --locked pytest -q
```

The compiler restores pinned modules and the Microsoft Graph extension from Microsoft's public registry. No Azure account is needed. The tests inspect emitted ARM, exercise invalid configuration and previews, and use synthetic registry responses. These checks are not evidence of a live deployment.

## Combined host image

From `infra/` with a clean application and input checkout and Docker, use the same [build context](image_context.py) as CI and the registry:

```sh
context=$(mktemp -d)
uv run --locked python image_context.py "$context/hub-image"
docker build -t hub-check "$context/hub-image"
```

The helper exports only the required files from one commit, not local configuration, evaluation data or prebuilt assets. The [Dockerfile](../src/backends/hub/Dockerfile) builds the UI with Node and copies only its compiled output into the Python runtime. The [UC-004 inputs](../data/synthetic/uc-004/README.md#inputs-and-evaluation) go separately into `/app/data/synthetic/uc-004/inputs/`, outside the static frontend. Only the manifest and its original PNGs are allowed. CI reads those files as the non-root user, checks the page and referenced assets and verifies that missing registration prevents startup. Remove the temporary build directory after use.
