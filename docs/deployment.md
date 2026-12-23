# Deployment and identity rehearsal

This is a rehearsal procedure, **not evidence of a deployed environment**. Follow [foundation package 3](implementation/hub-foundation.md#work-packages). Use a private operator terminal and the dedicated demo directory. Do not record commands with expanded values, dump configuration or attach raw deployment output, claims, URLs, credentials or identifiers to an issue.

## Before provisioning

Get the approvals recorded against [the foundation](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/1#issuecomment-7956451583). Do not start with a default spend, shared account or substitute tenant.

- Confirm the monthly amount, billing currency, acceptable cold start and an existing notification action group in the same subscription. The proposed group budget alerts Owners and that action group at 80% and 100% actual spend. **Not a cap:** charges can continue and a resource group budget does not cover separately billed platform resources outside that group.
- Confirm permission for subscription deployments, role assignments, Graph app and service principal management and regional registry builds. Confirm cleanup authority and subscription support for budgets.
- Review platform and directory audit retention. No diagnostic exports, product analytics, request logs or saved interactions are requested. This does not disable mandatory platform records. Review public service endpoints: the registry requires identity, with anonymous pulls and registry admin credentials disabled. Approve network boundaries before use. A managed tenant may apply policy that changes network settings after creation. Check the resulting settings and do not work around the policy.
- Use a clean reviewed revision, the [offline prerequisites and checks](../infra/README.md#offline-checks), Azure CLI and `azd`. Sign in interactively with `az login` and `azd auth login` in the approved directory. Check the selected subscription privately. No service principal credentials or shared accounts. Use a private local configuration directory for CLI state.

## Private configuration

Create a separate `azd env new` environment. Keep values only in the ignored `.azure/<environment>/.env`. Never use an existing non-hub resource group. Select the environment explicitly with `azd env select` before running any step. Avoid overrides in the parent shell.

| Input | Required value |
| --- | --- |
| `AZURE_ENV_NAME` | 3–24 lowercase letters, digits and hyphens, beginning with a letter and ending with a letter or digit |
| `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` | Approved private context matching the Azure CLI |
| `AZURE_LOCATION` | Azure location code for the [profile's preferred location](hub-profile.md#identity), without spaces and in lowercase |
| `AZURE_RESOURCE_GROUP` | Leave unset for bootstrap or use exactly `rg-post-hub-<environment>` |
| `HUB_MONTHLY_BUDGET`, `HUB_BUDGET_START` | Approved positive whole billing units and first day of the initial budget month as `YYYY-MM-01T00:00:00Z`; retain the same date on repeat |
| `HUB_ALERTS_RESOURCE_GROUP`, `HUB_ALERTS_NAME` | Existing Azure Monitor action group's resource group and name, not a contact address |
| `HUB_PHASE`, `HUB_IMAGE_DIGEST` | Start with `bootstrap` and `none`; later use the approved digest, never a tag |
| `HUB_APPROVED_ENV` | Set to the selected environment name only after approval; remove after the rehearsal. This operator safeguard is not a substitute for Azure access controls. |

## Provision from the repository root

For **each** phase inspect `azd provision --preview` privately before `azd provision --no-state`. Preview alone may skip hooks. The actual provision runs [preflight](../infra/preflight.py) to match the active context, require owner-approved inputs and check the ARM what-if result. Stop on missing or incomplete previews, unexpected deletions, changes outside the selected group, or any unapproved location. The template names a second platform-owned group `rg-post-hub-<environment>-platform-<token>`. A consumption-only environment did not create it in the rehearsal; if it appears, confirm its actual name. Never weaken checks to work around provider limitations.

1. **Bootstrap.** Provision the group, budget, consumption environment, Basic registry, pull identity and single-tenant registration. No app listener is created. Verify the service principal requires assignment, the only role is user-only `Presenter`, only ID-token issuance is enabled, no client secret exists, and only the generated web callback and local loopback redirect are registered. Check that the notification recipients resolve. Assign presenters individually through the approved administrator process, never to a group or application.
2. **Build the image.** Run the command below with `ENV_NAME` set to the selected environment name. The helper checks that the registry belongs to this environment and submits the same [allowlisted frontend and backend inputs](../infra/image_context.py) as CI, from one clean commit. The image serves the compiled UI and API behind the same Presenter check. Record the resulting `HUB_IMAGE_DIGEST` in the private environment.

   ```sh
   uv run --locked --project infra --env-file ".azure/$ENV_NAME/.env" python infra/prepare.py
   ```

3. **Stage.** Set `HUB_PHASE=stage`, preview and provision. This phase requests no ingress. Verify no listening application URL, the expected image digest, TCP readiness probe, a pull-only identity and no application secrets. The pull identity should be inaccessible to application code. Allow RBAC propagation and rerun staging if the first image pull fails.
4. **Release for rehearsal.** Verify the live `current` authentication configuration, then set `HUB_PHASE=release`, preview and provision with the same digest. The [release gate](../infra/check-auth.bicep) checks the staged image and requires the backend's `AZURE_TENANT_ID` and `HUB_CLIENT_ID` to match the tenant and sign-in app used by Easy Auth. A missing or duplicate setting, incorrect host mode, excluded path, unexpected issuer, audience or client, or any configured client secret, certificate or application secret must stop release. Only the HTTPS-protected origin should reach the single host.

## Live evidence required

Keep Presenter-only access and the automated role and tenant checks in force from the first build. Only the timing of the manual checks differs:

- **Foundation:** verify that an assigned Presenter receives `{"demos":[]}` from the hosted `/api/catalog` and anonymous requests are refused. No additional accounts are needed to build the workspace.
- **Next authorised interactive session:** verify [local Presenter sign-in with MSAL](../src/backends/README.md#local-sign-in) using the registered loopback redirect. Hosted sign-in does not verify the local flow.
- **First working demo, before release ([#14](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/14)):** complete the matrix on an isolated candidate with UC-004 in its manifest. Use a fresh session per account. Synthetic tests are not live evidence.

| Check | Expected result |
| --- | --- |
| Individually assigned Presenter | Local and hosted sign-in succeed. Open UC-004 from the candidate catalog, load its assets and a synthetic document, and confirm the API returns the expected data with `Cache-Control: no-store`. Verify mapped claims privately. |
| Anonymous direct requests to those same resources and `/api/catalog` | Authentication challenge or denial before routing; no hub bytes. Browser navigation is redirected to Microsoft sign-in. Other clients receive a 401 with a `Bearer` challenge. |
| Unassigned user in the demo directory, user from another directory, personal and application-only identities | Access to the same pages, assets, documents and API is refused. A missing route is not proof of denial. |
| Sign-out and cross-site submission | Same-origin sign-out invalidates access. A new direct request must reauthenticate. Cross-site mutations are refused. |
| Repeat and recover | Repeat the release with unchanged inputs. Check drift, group names, region, alert configuration, idle scaling and measured warm-up. Preview a second distinct name without applying it. |

Post only sanitised outcomes and timings to the foundation issue and link them from the release task. Stop on any failed identity check. Do not release the demo or mark HUB-011 Implemented while any live check is outstanding.

## Recovery and teardown

- If the boundary is uncertain, disable ingress immediately and stop the rehearsal. Restore the last reviewed digest through staging and release; never expose a diagnostic port.
- For a 401 after interactive sign-in, compare the deployed registration with Easy Auth and run the [synthetic host tests](../src/backends/hub/tests/test_host.py). A handler name alone does not establish the provider. Do not log identity headers, substitute a managed identity for the sign-in audience or relax tenant or role checks.
- Sign-in has no client secret to rotate or expire ([decision 0008](decisions/0008-sign-in-without-client-secret.md)). Do not add one to resolve a sign-in failure; investigate the registration and claims first.
- For an approved disposable environment, verify that only its expected resources are in scope. Remove individual assignments, then run interactive `azd down` in the selected environment. Check the application group, managed group, registry, role assignments and cost alerts. Have the directory administrator remove any remaining environment-specific registration and service principal; do not assume ARM group deletion handles Graph objects. Preserve the existing notification action group. Confirm cleanup privately before removing local environment state. In the rehearsal, deleting the Container Apps environment made `azd down` take about 25 minutes, so wait for it to finish. The application owner could delete the registration and service principal (Microsoft Graph keeps the registration in the directory recycle bin for 30 days). List the assignments on the service principal, with their principal types and roles, and confirm that they match the presenters you assigned before removing them. The rehearsal listed two assignments for a single presenter, which was not investigated before removal.

References checked 22 December 2026: [azd hooks](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/azd-extensibility), [ARM what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-what-if), [budget recipients](https://learn.microsoft.com/en-us/azure/templates/microsoft.consumption/2024-08-01/budgets), [managed image pull](https://learn.microsoft.com/en-us/azure/container-apps/managed-identity-image-pull), [Entra settings](https://learn.microsoft.com/en-us/azure/container-apps/authentication-entra) and [authentication schema](https://learn.microsoft.com/en-us/azure/templates/microsoft.app/containerapps/authconfigs).
