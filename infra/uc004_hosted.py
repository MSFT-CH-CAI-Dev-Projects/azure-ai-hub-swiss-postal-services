"""Preview gates for the retained hub's UC-004 Azure AI option (decision 0010)."""

import re
from collections.abc import Mapping

import uc004_trial as trial

OPTION = "hosted"
ANALYSIS = "Microsoft.CognitiveServices/accounts/FormRecognizer/documentmodels"
SERVICES = "/providers/microsoft.cognitiveservices/"
ROLES = "/providers/microsoft.authorization/roledefinitions/"
GRANTS = "/providers/microsoft.authorization/roleassignments/"
# Authenticated public HTTPS. What-if omits empty arrays, so add them back first.
NETWORK = {"defaultAction": "Allow", "ipRules": [], "virtualNetworkRules": []}


def is_ai_change(resource_id: str) -> bool:
    rid = resource_id.lower()
    return (
        SERVICES in rid
        or ROLES in rid
        or (GRANTS in rid and "/providers/microsoft.containerregistry/" not in rid)
    )


def _check_account(change: dict, name: str, kind: str, env: Mapping[str, str]):
    account = change.get("after") or {}
    settings = account.get("properties") or {}
    acl = settings.get("networkAcls") or {}
    network = {"ipRules": [], "virtualNetworkRules": [], **acl}
    expected = {
        "customSubDomainName": name,
        "disableLocalAuth": True,
        "publicNetworkAccess": "Enabled",
        "restrictOutboundNetworkAccess": True,
        "a365LoggingEnabled": False,
    }
    if kind == "OpenAI":
        expected["storedCompletionsDisabled"] = True
    if (
        account.get("kind") != kind
        or account.get("sku") != {"name": "S0"}
        or account.get("location") != env["AZURE_LOCATION"]
        or (account.get("tags") or {}).get("azd-env-name") != env["AZURE_ENV_NAME"]
        or (account.get("identity") or {}).get("type", "None") != "None"
        or settings.get("locations")
        or any(settings.get(key) != value for key, value in expected.items())
        or network != {**NETWORK, **({"bypass": "None"} if kind == "OpenAI" else {})}
    ):
        raise ValueError("Unexpected hosted AI account or network settings")


def check_preview(preview: dict, env: Mapping[str, str], group: str) -> None:
    """Allow exactly the two accounts, the pinned model and, on release, two grants."""
    changes = {c["resourceId"].lower(): c for c in preview["changes"]}
    if len(changes) != len(preview["changes"]):
        raise ValueError("Duplicate change in the hosted AI preview")
    subscription = f"/subscriptions/{env['AZURE_SUBSCRIPTION_ID']}".lower()
    root = f"{subscription}/resourcegroups/{group}"
    (budget,) = [
        rid
        for rid in changes
        if re.fullmatch(
            re.escape(root + "/providers/microsoft.consumption/budgets/budget-")
            + "[a-z0-9]{13}",
            rid,
        )
    ]
    token = budget[-13:]
    accounts = f"{root}{SERVICES}accounts/"
    documents, drafting = f"{accounts}docs-{token}", f"{accounts}draft-{token}"
    model = f"{drafting}/deployments/question-{token}"
    expected = {documents, drafting, model}

    release = env["HUB_PHASE"] == "release"
    principal = env.get("HUB_HOST_PRINCIPAL_ID", "")
    if release:
        roles = [rid for rid in changes if rid.startswith(root + ROLES)]
        if len(roles) != 1 or not re.fullmatch(
            re.escape(root + ROLES) + trial.GUID, roles[0]
        ):
            raise ValueError("Expected one hosted analysis role")
        role = roles[0]
        grants = {
            trial.assignment_id(documents, principal, role): role,
            trial.assignment_id(
                drafting, principal, subscription + ROLES + trial.OPENAI_USER
            ): subscription + ROLES + trial.OPENAI_USER,
        }
        expected |= {role, *grants}
    if {rid for rid, c in changes.items() if is_ai_change(rid)} != expected:
        raise ValueError("Unexpected or missing hosted AI resources or grants")

    _check_account(changes[documents], f"docs-{token}", "FormRecognizer", env)
    _check_account(changes[drafting], f"draft-{token}", "OpenAI", env)
    deployment = changes[model].get("after") or {}
    settings = deployment.get("properties") or {}
    if (
        deployment.get("sku") != {"name": "Standard", "capacity": trial.CAPACITY}
        or (settings.get("model") or {}) | trial.MODEL != settings.get("model")
        or settings.get("versionUpgradeOption") != "NoAutoUpgrade"
        or settings.get("serviceTier", "Default") != "Default"
        or {"routing", "spilloverDeploymentName"} & settings.keys()
    ):
        raise ValueError("Unexpected deployment or processing boundary")
    if not release:
        return

    definition = (changes[role].get("after") or {}).get("properties") or {}
    permissions = definition.get("permissions") or [{}]
    if (
        definition.get("type") != "CustomRole"
        or [s.lower() for s in definition.get("assignableScopes", [])] != [root]
        or len(permissions) != 1
        or {"actions": [], "notActions": [], "notDataActions": [], **permissions[0]}
        != {
            "actions": [],
            "notActions": [],
            "notDataActions": [],
            "dataActions": [
                f"{ANALYSIS}:analyze/action",
                f"{ANALYSIS}/analyzeresults/read",
            ],
        }
    ):
        raise ValueError("Unexpected analysis permissions")
    for assignment, grant in grants.items():
        access = (changes[assignment].get("after") or {}).get("properties") or {}
        if (
            # What-if omits principalType; the live readback confirms it.
            access.get("principalType", "ServicePrincipal") != "ServicePrincipal"
            or access.get("principalId") != principal
            or access.get("roleDefinitionId", "").lower() != grant
        ):
            raise ValueError("Unexpected hosted AI access")
