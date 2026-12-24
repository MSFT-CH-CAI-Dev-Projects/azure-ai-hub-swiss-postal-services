"""Offline checks of the retained hub's UC-004 Azure AI option (decision 0010)."""

import json
import subprocess
from datetime import UTC, datetime
from os.path import relpath
from unittest.mock import Mock

import pytest

import preflight
import uc004_hosted as hosted
import uc004_trial as trial
from test_uc004 import SERVICES

PRINCIPAL = "00000000-0000-0000-0000-000000000009"


@pytest.fixture
def env():
    return {
        "AZURE_ENV_NAME": "demo1",
        "AZURE_LOCATION": preflight.approved_location(),
        "AZURE_SUBSCRIPTION_ID": "00000000-0000-0000-0000-000000000000",
        "AZURE_TENANT_ID": "synthetic",
        "HUB_MONTHLY_BUDGET": "1",
        "HUB_BUDGET_START": "2026-12-01T00:00:00Z",
        "HUB_ALERTS_RESOURCE_GROUP": "existing",
        "HUB_ALERTS_NAME": "alerts",
        "HUB_PHASE": "release",
        "HUB_IMAGE_DIGEST": "sha256:" + "a" * 64,
        "HUB_APPROVED_ENV": "demo1",
        "HUB_UC004_AI": "hosted",
        "HUB_HOST_PRINCIPAL_ID": PRINCIPAL,
    }


def test_hosted_option_is_explicit_and_never_mixed_with_the_trial(env):
    assert preflight.validate(env) == "rg-post-hub-demo1"
    for invalid in (
        {"HUB_UC004_AI": "public"},
        {"HUB_HOST_PRINCIPAL_ID": ""},
        {"HUB_TRIAL_CLIENT_IPV4": "192.0.0.9"},
        {
            "HUB_PHASE": trial.PHASE,
            "HUB_IMAGE_DIGEST": "none",
            "HUB_TRIAL_APPROVAL": "uc-004-swiss-standard",
            "HUB_TRIAL_CLIENT_IPV4": "192.0.0.9",
            "HUB_TRIAL_PRINCIPAL_ID": PRINCIPAL,
            "HUB_BUDGET_START": datetime.now(UTC).strftime("%Y-%m-01T00:00:00Z"),
        },
    ):
        with pytest.raises(ValueError):
            preflight.validate({**env, **invalid})
    bootstrap = {**env, "HUB_PHASE": "bootstrap", "HUB_IMAGE_DIGEST": "none"}
    assert preflight.validate({**bootstrap, "HUB_HOST_PRINCIPAL_ID": ""})


def test_release_grants_only_the_staged_apps_own_identity(env, monkeypatch):
    context = [env["AZURE_SUBSCRIPTION_ID"], env["AZURE_TENANT_ID"]]
    for apps in ([], ["other"], [PRINCIPAL, "other"]):
        monkeypatch.setattr(preflight, "run_json", Mock(side_effect=[context, apps]))
        with pytest.raises(ValueError, match="identity"):
            preflight.check_context(env)
    monkeypatch.setattr(preflight, "run_json", Mock(side_effect=[context, [PRINCIPAL]]))
    assert preflight.check_context(env) == "rg-post-hub-demo1"


def test_hosted_accounts_use_entra_over_public_https_only(tmp_path):
    params = tmp_path / "services.bicepparam"
    params.write_text(
        f"using '{relpath(SERVICES, tmp_path)}'\n"
        "param location = 'testregion'\n"
        "param token = 'abcdefghijklm'\n"
        "param tags = {}\n"
        "param deploymentName = 'question'\n"
        "param capacity = 10\n"
        "param publicAccess = true\n"
    )
    subprocess.run(["bicep", "snapshot", params], check=True)
    snapshot = json.loads(params.with_suffix(".snapshot.json").read_text())
    assert not snapshot["diagnostics"]
    accounts = [r for r in snapshot["predictedResources"] if "kind" in r]
    assert len(accounts) == 2
    for account in accounts:
        settings = account["properties"]
        assert settings["disableLocalAuth"]
        assert settings["publicNetworkAccess"] == "Enabled"
        assert settings["networkAcls"]["defaultAction"] == "Allow"
        assert not settings["networkAcls"]["ipRules"]
    template = json.loads(
        subprocess.check_output(["bicep", "build", SERVICES, "--stdout"])
    )
    assert "Do not combine trial and hosted access." in json.dumps(template)


def preview(tmp_path, env):
    """Turn a local snapshot into what-if changes, which omit principalType."""
    params = tmp_path / "main.bicepparam"
    values = {
        "environmentName": env["AZURE_ENV_NAME"],
        "location": env["AZURE_LOCATION"],
        "monthlyBudget": "1",
        "startDate": env["HUB_BUDGET_START"],
        "alertsGroup": "existing",
        "alertsName": "alerts",
        "phase": env["HUB_PHASE"],
        "digest": env["HUB_IMAGE_DIGEST"],
        "uc004Ai": env["HUB_UC004_AI"],
        "hostPrincipalId": env["HUB_HOST_PRINCIPAL_ID"],
    }
    params.write_text(
        f"using '{relpath(preflight.INFRA / 'main.bicep', tmp_path)}'\n"
        + "".join(f"param {k} = '{v}'\n" for k, v in values.items())
    )
    subprocess.run(
        [
            "bicep",
            "snapshot",
            params,
            "--subscription-id",
            env["AZURE_SUBSCRIPTION_ID"],
        ],
        check=True,
    )
    snapshot = json.loads(params.with_suffix(".snapshot.json").read_text())
    assert not snapshot["diagnostics"]
    resources = [r for r in snapshot["predictedResources"] if "id" in r]
    accounts = {r["kind"]: r["id"] for r in resources if "kind" in r}
    changes = []
    for resource in resources:
        access = resource.get("properties", {})
        kind = access.pop("principalType", None)
        if kind == "ServicePrincipal" and "Registry" not in resource["id"]:
            assert access["principalId"] == PRINCIPAL
            role = access["roleDefinitionId"]
            scope = accounts[
                "OpenAI" if role.endswith(trial.OPENAI_USER) else "FormRecognizer"
            ]
            expected = trial.assignment_id(scope, PRINCIPAL, role)
            assert resource["id"].lower() == expected.lower()
        changes.append(
            {"changeType": "Create", "resourceId": resource["id"], "after": resource}
        )
    return {"status": "Succeeded", "changes": changes}


def check(env, result, monkeypatch):
    monkeypatch.setattr(preflight, "check_context", lambda _: "rg-post-hub-demo1")
    monkeypatch.setattr(preflight, "preview_deployment", lambda _: result)
    preflight.preflight(env)


@pytest.mark.parametrize("phase", ["bootstrap", "stage", "release"])
def test_hosted_preview_allows_only_the_planned_ai(tmp_path, env, phase, monkeypatch):
    env.update(HUB_PHASE=phase)
    if phase == "bootstrap":
        env.update(HUB_IMAGE_DIGEST="none")
    result = preview(tmp_path, env)
    check(env, result, monkeypatch)
    ai = [c for c in result["changes"] if hosted.is_ai_change(c["resourceId"])]
    assert len(ai) == (6 if phase == "release" else 3)
    with pytest.raises(ValueError, match="hub preview"):
        check({**env, "HUB_UC004_AI": ""}, result, monkeypatch)
    resources = {c["after"]["type"]: c["after"] for c in ai}
    model = resources["Microsoft.CognitiveServices/accounts/deployments"]
    (documents, drafting) = sorted(
        (c["after"] for c in ai if "kind" in c["after"]), key=lambda r: r["kind"]
    )
    mutations = [
        (documents["properties"]["networkAcls"], "defaultAction", "Deny"),
        (documents["properties"], "disableLocalAuth", False),
        (drafting["properties"], "storedCompletionsDisabled", False),
        (drafting["properties"]["networkAcls"], "ipRules", [{"value": "192.0.0.9"}]),
        (drafting, "location", "other"),
        (model["sku"], "name", "GlobalStandard"),
        (model["properties"]["model"], "version", "other"),
    ]
    if phase == "release":
        role = resources["Microsoft.Authorization/roleDefinitions"]
        assignment = resources["Microsoft.Authorization/roleAssignments"]
        grant = assignment["properties"]
        mutations += [
            (role["properties"]["permissions"][0], "dataActions", ["*"]),
            (grant, "principalId", "*******"),
            (grant, "principalId", "other"),
            (grant, "roleDefinitionId", "other"),
        ]
    if phase == "release":
        grant["principalType"] = "User"
        with pytest.raises(ValueError, match="access"):
            check(env, result, monkeypatch)
        grant["principalType"] = "ServicePrincipal"
        check(env, result, monkeypatch)
        del grant["principalType"]
    for target, key, bad in mutations:
        original = target[key]
        target[key] = bad
        with pytest.raises(ValueError):
            check(env, result, monkeypatch)
        target[key] = original
    check(env, result, monkeypatch)

    root = f"/subscriptions/{env['AZURE_SUBSCRIPTION_ID']}/resourceGroups/"
    for extra in (
        "rg-post-hub-demo1/providers/Microsoft.CognitiveServices/accounts/other",
        "rg-post-hub-demo1/providers/Microsoft.Authorization/roleAssignments/other",
        (
            "rg-post-hub-demo1/providers/Microsoft.App/containerApps/hub/providers/"
            "Microsoft.Insights/diagnosticSettings/export"
        ),
    ):
        added = {"changeType": "Create", "resourceId": root + extra, "after": {}}
        with pytest.raises(ValueError):
            check(env, {**result, "changes": [*result["changes"], added]}, monkeypatch)
    if phase == "release":
        missing = [c for c in result["changes"] if c["after"] is not assignment]
        with pytest.raises(ValueError):
            check(env, {**result, "changes": missing}, monkeypatch)


def test_grants_follow_the_staged_app_and_wait_for_release():
    template = json.loads(
        subprocess.check_output(
            ["bicep", "build", preflight.INFRA / "main.bicep", "--stdout"]
        )
    )
    resources = template["resources"]
    access = resources["hostedAccess"]
    assert "'release'" in access["condition"]
    assert {"host", "hostedServices"} <= set(access["dependsOn"])
    assert access["properties"]["parameters"]["principalType"] == {
        "value": "ServicePrincipal"
    }
    assert access["properties"]["parameters"]["servicePrincipalId"] == {
        "value": "[parameters('hostPrincipalId')]"
    }
    assert "budget" in resources["hostedServices"]["dependsOn"]
    # Not secret, and what-if can't compute grant IDs from a secure value.
    assert template["parameters"]["hostPrincipalId"]["type"] == "string"
    assert "host" in template["outputs"]["HUB_HOST_PRINCIPAL_ID"]["value"]
