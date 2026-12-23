"""Offline exercise of the trial gates, using only invented data and local Bicep."""

import json
import subprocess
from datetime import UTC, datetime
from decimal import Decimal
from os.path import relpath
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import preflight
import uc004_trial as trial


@pytest.fixture
def env():
    return {
        "AZURE_ENV_NAME": "demo1",
        "AZURE_LOCATION": preflight.approved_location(),
        "AZURE_SUBSCRIPTION_ID": "00000000-0000-0000-0000-000000000000",
        "AZURE_TENANT_ID": "synthetic",
        "HUB_MONTHLY_BUDGET": "1",
        "HUB_BUDGET_START": datetime.now(UTC).strftime("%Y-%m-01T00:00:00Z"),
        "HUB_ALERTS_RESOURCE_GROUP": "existing",
        "HUB_ALERTS_NAME": "alerts",
        "HUB_PHASE": trial.PHASE,
        "HUB_IMAGE_DIGEST": "none",
        "HUB_APPROVED_ENV": "demo1",
        "HUB_TRIAL_APPROVAL": "uc-004-swiss-standard",
        "HUB_TRIAL_CLIENT_IPV4": "192.0.0.9",
        "HUB_TRIAL_PRINCIPAL_ID": "00000000-0000-0000-0000-000000000001",
    }


def test_trial_requires_explicit_approval_and_one_public_address(env):
    assert preflight.validate(env) == "rg-post-hub-demo1"
    for invalid in (
        {"HUB_PHASE": "bootstrap"},
        {"HUB_TRIAL_APPROVAL": ""},
        {"HUB_MONTHLY_BUDGET": "2"},
        {"HUB_BUDGET_START": "2000-01-01T00:00:00Z"},
        {"HUB_TRIAL_PRINCIPAL_ID": ""},
        {"HUB_IMAGE_DIGEST": "sha256:" + "a" * 64},
        {"AZURE_LOCATION": "other"},
    ):
        with pytest.raises(ValueError):
            preflight.validate({**env, **invalid})
    for ip in ("", "1.2.3", "::1", "0.0.0.0", "10.1.2.3", "224.0.0.1", "192.0.0.9/32"):
        with pytest.raises(ValueError, match="IPv4"):
            preflight.validate({**env, "HUB_TRIAL_CLIENT_IPV4": ip})


def test_signed_in_developer_new_group_and_alert_destination(env, monkeypatch):
    identity = [env["AZURE_SUBSCRIPTION_ID"], env["AZURE_TENANT_ID"]]
    user = env["HUB_TRIAL_PRINCIPAL_ID"]
    for responses in (
        [identity, "other"],
        [identity, user, True],
        [identity, user, False, False],
    ):
        monkeypatch.setattr(preflight, "run_json", Mock(side_effect=responses))
        with pytest.raises(ValueError):
            preflight.check_context(env)


def test_private_parameters_use_stdin_and_are_optional_for_the_hub(env, monkeypatch):
    def run(args, **kwargs):
        if args[0] == "bicep":
            return
        assert args[args.index("--parameters") + 1] == "@-"
        assert env["HUB_TRIAL_PRINCIPAL_ID"] not in str(args)
        assert env["HUB_TRIAL_CLIENT_IPV4"] not in str(args)
        return SimpleNamespace(stdout=kwargs["input"])

    monkeypatch.setattr(subprocess, "run", run)
    params = preflight.preview_deployment(env)
    assert params["trialPrincipalId"]["value"] == env["HUB_TRIAL_PRINCIPAL_ID"]
    assert params["trialClientIPv4"]["value"] == env["HUB_TRIAL_CLIENT_IPV4"]
    hub = {k: v for k, v in env.items() if not k.startswith("HUB_TRIAL_")}
    params = preflight.preview_deployment({**hub, "HUB_PHASE": "bootstrap"})
    assert not {"trialClientIPv4", "trialPrincipalId"} & params.keys()


def test_normal_preflight_rejects_unexpected_services_and_grants(env, monkeypatch):
    group = "rg-post-hub-demo1"
    prefix = f"/resourceGroups/{group}/providers/"
    change = {"changeType": "Create"}
    monkeypatch.setattr(preflight, "check_context", lambda _: group)
    monkeypatch.setattr(
        preflight,
        "preview_deployment",
        lambda _: {"status": "Succeeded", "changes": [change]},
    )
    hub = {k: v for k, v in env.items() if not k.startswith("HUB_TRIAL_")}
    for phase in ("bootstrap", "stage", "release"):
        hub["HUB_PHASE"] = phase
        change["resourceId"] = prefix + "Microsoft.ContainerRegistry/registries/demo"
        preflight.preflight(hub)
        for path in (
            "Microsoft.CognitiveServices/accounts/other",
            "Microsoft.Authorization/roleDefinitions/other",
            "Microsoft.Authorization/roleAssignments/other",
        ):
            change["resourceId"] = prefix + path
            with pytest.raises(ValueError, match="hub preview"):
                preflight.preflight(hub)


def test_pricing_uses_exact_regional_offers_and_fails_closed(env, monkeypatch):
    names = ["NoCachedContextToken", "GeneratedToken", "CachedContextToken"]
    sku = {
        "name": "Standard",
        "usageName": "regional",
        "costs": [{"name": n, "offeringId": n, "unit": "1M Tokens"} for n in names],
    }
    model = {**trial.MODEL, "skus": [{"name": "GlobalStandard"}, sku]}
    usage = {"name": {"value": "regional"}, "limit": 10, "currentValue": 0}
    price = {
        "type": "Consumption",
        "tierMinimumUnits": 0,
        "includedQuantity": 0,
        "unitPriceinBillingCurrency": 2,
        "unitEffectivePriceInBillingCurrency": 2,
    }
    quotes = [
        {"id": n, "billingCurrency": "USD", "prices": [price], "unitOfMeasure": "1M"}
        for n in names
    ]
    suffix = "&$skiptoken=next"

    def run(*args):
        url = args[args.index("-u") + 1]
        if "/models?" in url:
            if "$skiptoken" not in url:
                route = url.format(subscriptionId=env["AZURE_SUBSCRIPTION_ID"])
                return {"value": [], "nextLink": route + suffix}
            return {"value": [{"kind": "OpenAI", "skuName": "S0", "model": model}]}
        if "/usages?" in url:
            return {"value": [usage]}
        if "/modelCapacities?" in url:
            return {
                "value": [
                    {"properties": {"skuName": "Standard", "availableCapacity": 10}}
                ]
            }
        assert json.loads(args[args.index("--body") + 1]) == {
            "location": env["AZURE_LOCATION"],
            "ids": names,
        }
        return quotes

    monkeypatch.setattr(trial, "page_rate", lambda *args: Decimal(10))
    trial.check_prices_and_capacity(env, run)
    suffix = ""
    with pytest.raises(ValueError, match="Repeated"):
        trial.check_prices_and_capacity(env, run)
    suffix = "&api-version=other"
    with pytest.raises(ValueError, match="Unexpected"):
        trial.check_prices_and_capacity(env, run)
    suffix = "&$skiptoken=next"
    usage["currentValue"] = 1
    with pytest.raises(ValueError, match="quota"):
        trial.check_prices_and_capacity(env, run)
    usage["currentValue"] = 0
    for target, key, bad in (
        (price, "unitEffectivePriceInBillingCurrency", 1000),
        (price, "unitPriceinBillingCurrency", 0),
        (price, "unitEffectivePriceInBillingCurrency", float("nan")),
        (price, "includedQuantity", 1),
        (quotes[0], "unitOfMeasure", "1K"),
        (quotes[0], "id", "global"),
        (quotes[0], "billingCurrency", "other"),
    ):
        with monkeypatch.context() as patch:
            patch.setitem(target, key, bad)
            with pytest.raises(ValueError, match="price|CHF"):
                trial.check_prices_and_capacity(env, run)
    quotes.pop()
    with pytest.raises(ValueError, match="price"):
        trial.check_prices_and_capacity(env, run)
    sku["costs"].pop()
    with pytest.raises(ValueError, match="offers"):
        trial.check_prices_and_capacity(env, run)


def snapshot(tmp_path, env, phase):
    params = tmp_path / "main.bicepparam"
    values = {
        "environmentName": env["AZURE_ENV_NAME"],
        "location": env["AZURE_LOCATION"],
        "monthlyBudget": "1",
        "startDate": env["HUB_BUDGET_START"],
        "alertsGroup": "existing",
        "alertsName": "alerts",
        "phase": phase,
        "digest": "none"
        if phase in ("bootstrap", trial.PHASE)
        else "sha256:" + "a" * 64,
    }
    if phase == trial.PHASE:
        values.update(
            trialClientIPv4=env["HUB_TRIAL_CLIENT_IPV4"],
            trialPrincipalId=env["HUB_TRIAL_PRINCIPAL_ID"],
        )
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
    result = json.loads(params.with_suffix(".snapshot.json").read_text())
    assert not result["diagnostics"]
    return result["predictedResources"]


@pytest.mark.parametrize("phase", ["bootstrap", "stage", "release"])
def test_regular_deployments_still_provision_the_hub_not_ai(tmp_path, env, phase):
    types = {r["type"] for r in snapshot(tmp_path, env, phase)}
    assert not any(t.startswith("Microsoft.CognitiveServices/") for t in types)
    assert {
        "Microsoft.Consumption/budgets",
        "Microsoft.ContainerRegistry/registries",
        "Microsoft.App/managedEnvironments",
    } <= types
    assert ("Microsoft.App/containerApps" in types) == (phase != "bootstrap")


def test_trial_budget_precedes_accounts_and_grants():
    template = json.loads(
        subprocess.check_output(
            ["bicep", "build", preflight.INFRA / "main.bicep", "--stdout"]
        )
    )
    resources = template["resources"]
    assert "budget" in resources["trialServices"]["dependsOn"]
    assert "trialServices" in resources["trialAccess"]["dependsOn"]
    assert "budget" in resources["foundation"]["dependsOn"]
    for key in ("trialClientIPv4", "trialPrincipalId"):
        assert template["parameters"][key]["type"] == "securestring"


def test_only_trial_resources_are_previewed_and_wider_access_is_blocked(tmp_path, env):
    group = preflight.validate(env)
    resources = snapshot(tmp_path, env, trial.PHASE)
    # Fill only what snapshots cannot evaluate from secure inputs. Mirror ARM's mask.
    accounts = {r["kind"]: r for r in resources if "kind" in r}
    for kind, account in accounts.items():
        account["properties"].update(
            publicNetworkAccess="Enabled",
            networkAcls={
                "defaultAction": "Deny",
                **({"bypass": "None"} if kind == "OpenAI" else {}),
                "ipRules": [{"value": env["HUB_TRIAL_CLIENT_IPV4"]}],
            },
        )
    grants = [r for r in resources if r["type"].endswith("/roleAssignments")]
    for resource in grants:
        access = resource["properties"]
        assert access.pop("principalType") == "User"
        assert access["principalId"] == "[parameters('trialPrincipalId')]"
        access["principalId"] = "*******"
        role = access["roleDefinitionId"]
        kind = "OpenAI" if role.endswith(trial.OPENAI_USER) else "FormRecognizer"
        scope = accounts[kind]["id"]
        assert scope in resource["id"]
        resource["id"] = trial.assignment_id(scope, env["HUB_TRIAL_PRINCIPAL_ID"], role)
    changes = [
        {"changeType": "Create", "resourceId": r["id"], "after": r} for r in resources
    ]
    preview = {"status": "Succeeded", "changes": changes}
    trial.check_preview(preview, env, group)
    with pytest.raises(ValueError, match="access"):
        trial.check_preview(preview, {**env, "HUB_TRIAL_PRINCIPAL_ID": "other"}, group)
    (model,) = [r for r in resources if r["type"].endswith("/deployments")]
    (budget,) = [r for r in resources if r["type"].endswith("/budgets")]
    (role,) = [r for r in resources if r["type"].endswith("/roleDefinitions")]
    notification = budget["properties"]["notifications"]["actual-80"]
    for target, key, bad in (
        (changes[0], "changeType", "Modify"),
        (notification, "contactGroups", ["other"]),
        (role["properties"]["permissions"][0], "dataActions", ["*"]),
        (grants[0]["properties"], "roleDefinitionId", "other"),
        (grants[1]["properties"], "principalId", "other"),
        (model["sku"], "name", "GlobalStandard"),
        (model["sku"], "capacity", 20),
        (model["properties"]["model"], "version", "other"),
        (
            accounts["FormRecognizer"]["properties"]["networkAcls"],
            "defaultAction",
            "Allow",
        ),
        (accounts["OpenAI"]["properties"]["networkAcls"], "bypass", "AzureServices"),
    ):
        original = target[key]
        target[key] = bad
        with pytest.raises(ValueError):
            trial.check_preview(preview, env, group)
        target[key] = original
