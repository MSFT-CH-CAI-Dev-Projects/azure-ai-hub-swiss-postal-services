"""Check UC-004's emitted ARM contracts without provisioning a resource."""

import json
import subprocess
from os.path import relpath

from preflight import INFRA

SERVICES = INFRA / "uc-004-services.bicep"


def test_local_trial_allows_one_client_not_a_network(tmp_path):
    # Snapshots intentionally do not evaluate supplied secure parameters.
    params = tmp_path / "network.bicepparam"
    params.write_text(
        "using none\n"
        f"import {{ trialNetwork }} from '{relpath(SERVICES, tmp_path)}'\n"
        "param single = trialNetwork('192.0.2.10')\n"
        "param subnet = trialNetwork('192.0.2.0/24')\n"
        "param wildcard = trialNetwork('0.0.0.0')\n"
        "param ipv6 = trialNetwork('::1')\n"
    )
    subprocess.run(["bicep", "build-params", params], check=True)
    rules = json.loads(params.with_suffix(".json").read_text())["parameters"]
    assert rules["single"]["value"] == {
        "publicNetworkAccess": "Enabled",
        "networkAcls": {
            "defaultAction": "Deny",
            "ipRules": [{"value": "192.0.2.10"}],
            "virtualNetworkRules": [],
        },
    }
    assert all(rules[name]["value"] is None for name in ("subnet", "wildcard", "ipv6"))


def test_regional_services_default_to_no_public_access_or_wider_inference(tmp_path):
    params = tmp_path / "services.bicepparam"
    params.write_text(
        f"using '{relpath(SERVICES, tmp_path)}'\n"
        "param location = 'testregion'\n"
        "param token = 'abcdefghijklm'\n"
        "param tags = { 'azd-env-name': 'trial' }\n"
        "param deploymentName = 'draft-trial'\n"
        "param capacity = 1\n"
    )
    subprocess.run(["bicep", "snapshot", params], check=True)
    snapshot = json.loads(params.with_suffix(".snapshot.json").read_text())
    assert not snapshot["diagnostics"]
    resources = snapshot["predictedResources"]
    assert len(resources) == 3
    assert all(r["tags"]["azd-env-name"] == "trial" for r in resources)
    accounts = {r["kind"]: r for r in resources if "kind" in r}
    assert accounts.keys() == {"FormRecognizer", "OpenAI"}
    for account in accounts.values():
        assert account["location"] == "testregion"
        assert account["sku"]["name"] == "S0"
        settings = account["properties"]
        assert settings["customSubDomainName"] == account["name"]
        assert settings["disableLocalAuth"]
        assert settings["publicNetworkAccess"] == "Disabled"
        assert settings["networkAcls"] == {
            "defaultAction": "Deny",
            **({"bypass": "None"} if account["kind"] == "OpenAI" else {}),
            "ipRules": [],
            "virtualNetworkRules": [],
        }
        assert settings["restrictOutboundNetworkAccess"]
        assert not settings["a365LoggingEnabled"]
        assert "locations" not in settings
    drafting = accounts["OpenAI"]
    assert drafting["properties"]["storedCompletionsDisabled"]
    (model,) = [r for r in resources if r["type"].endswith("/deployments")]
    assert model["name"] == f"{drafting['name']}/draft-trial"
    assert model["sku"] == {"name": "Standard", "capacity": 1}
    assert model["properties"]["model"] == {
        "format": "OpenAI",
        "name": "gpt-5.1",
        "version": "2025-11-13",
    }
    assert model["properties"]["versionUpgradeOption"] == "NoAutoUpgrade"
    assert model["properties"]["serviceTier"] == "Default"
    assert not {"routing", "spilloverDeploymentName"} & model["properties"].keys()


def test_analysis_and_drafting_grants_are_separate_and_account_scoped():
    template = json.loads(
        subprocess.check_output(
            ["bicep", "build", str(INFRA / "uc-004-access.bicep"), "--stdout"]
        )
    )
    assert template["parameters"]["principalId"]["type"] == "securestring"
    assert template["parameters"]["servicePrincipalId"]["type"] == "string"
    principal = template["variables"]["principal"]
    assert (
        "fail(" in principal
        and "equals(length(variables('candidate')), 36)" in principal
    )
    assert set(template["parameters"]["principalType"]["allowedValues"]) == {
        "ServicePrincipal",
        "User",
    }
    assert not template.get("outputs")
    resources = template["resources"]
    writes = {k for k, r in resources.items() if not r.get("existing")}
    assert writes == {"analyser", "documentGrant", "draftingGrant"}
    role = resources["analyser"]["properties"]
    assert role["assignableScopes"] == ["[resourceGroup().id]"]
    (permission,) = role["permissions"]
    assert not permission["actions"]
    prefix = "Microsoft.CognitiveServices/accounts/FormRecognizer/documentmodels"
    assert set(permission["dataActions"]) == {
        f"{prefix}:analyze/action",
        f"{prefix}/analyzeresults/read",
    }
    for grant, account in (
        ("documentGrant", "documentAccount"),
        ("draftingGrant", "draftingAccount"),
    ):
        assignment = resources[grant]
        assert assignment["scope"] == (
            f"[resourceId('Microsoft.CognitiveServices/accounts', parameters('{account}'))]"
        )
        assert assignment["properties"]["principalId"] == "[variables('principal')]"
        assert (
            assignment["properties"]["principalType"] == "[parameters('principalType')]"
        )
    assert "analyser" in resources["documentGrant"]["dependsOn"]
    assert (
        resources["analyser"]["name"][1:-1]
        in resources["documentGrant"]["properties"]["roleDefinitionId"]
    )
    assert (
        "5e0bd9bd-7b93-4f28-af87-19fc36ad61bd"
        in resources["draftingGrant"]["properties"]["roleDefinitionId"]
    )
