"""Offline deployment checks. Never call a live directory, vault or subscription."""

import json
import subprocess
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from preflight import INFRA, approved_location, check_context, check_preview, validate
from prepare import SECRET, ensure_credential


@pytest.fixture
def env():
    return {
        "AZURE_ENV_NAME": "demo1",
        "AZURE_LOCATION": approved_location(),
        "HUB_MONTHLY_BUDGET": "1",
        "HUB_BUDGET_START": "2026-12-01T00:00:00Z",
        "HUB_ALERTS_RESOURCE_GROUP": "existing",
        "HUB_ALERTS_NAME": "alerts",
        "HUB_PHASE": "bootstrap",
        "HUB_IMAGE_DIGEST": "none",
    }


def test_environment_is_not_approval(env, monkeypatch):
    with pytest.raises(ValueError, match="approval"):
        check_context(env)
    env.update(
        HUB_APPROVED_ENV=env["AZURE_ENV_NAME"],
        AZURE_SUBSCRIPTION_ID="synthetic",
        AZURE_TENANT_ID="synthetic",
    )
    monkeypatch.setattr("preflight.run_json", lambda *args: ["other", "synthetic"])
    with pytest.raises(ValueError, match="context"):
        check_context(env)


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("AZURE_ENV_NAME", ""),
        ("AZURE_RESOURCE_GROUP", "rg-post-hub-"),
        ("AZURE_RESOURCE_GROUP", "RG-post-hub-demo1"),
        ("AZURE_RESOURCE_GROUP", "rg-post-hub-demo2"),
        ("AZURE_LOCATION", "unapproved"),
        ("HUB_MONTHLY_BUDGET", "0"),
        ("HUB_BUDGET_START", "2026-13-01T00:00:00Z"),
        ("HUB_ALERTS_NAME", ""),
        ("HUB_PHASE", "release"),
    ],
)
def test_reject_before_deployment(env, key, value):
    with pytest.raises(ValueError):
        validate({**env, key: value})


def test_preview_checks_every_change_and_managed_group(env):
    group = validate(env)
    assert group != validate({**env, "AZURE_ENV_NAME": "demo2"})
    item = {
        "resourceId": f"/resourceGroups/{group}",
        "changeType": "Create",
        "after": {"location": approved_location()},
    }
    managed = {
        **item,
        "after": {
            "properties": {
                "infrastructureResourceGroup": f"{group}-platform-abcdefghijklm"
            }
        },
    }
    check_preview({"changes": [item, managed]}, group)
    for override in (
        {"resourceId": "/resourceGroups/rg-other/providers/example/app"},
        {"after": {"properties": {"infrastructureResourceGroup": "ME_other"}}},
        {"after": {"location": "other"}},
        {"changeType": "Ignore"},
        {"changeType": "Delete"},
    ):
        with pytest.raises(ValueError):
            check_preview({"changes": [item, {**item, **override}]}, group)
    with pytest.raises(ValueError):
        check_preview({"changes": []}, group)


def compiled():
    return json.loads(
        subprocess.check_output(
            ["bicep", "build", str(INFRA / "main.bicep"), "--stdout"]
        )
    )


def test_environment_saves_no_logs_without_an_unsupported_destination():
    resources = compiled()["resources"]["foundation"]["properties"]["template"]
    environment = resources["resources"]["environment"]["properties"]
    assert "appLogsConfiguration" not in environment


def test_compiled_release_cannot_open_ingress_before_authentication():
    template = compiled()
    resources = template["resources"]
    assert resources["principal"]["properties"]["appRoleAssignmentRequired"]
    registration = resources["registration"]["properties"]
    assert registration["signInAudience"] == "AzureADMyOrg"
    assert [
        (r["value"], r["allowedMemberTypes"]) for r in registration["appRoles"]
    ] == [("Presenter", ["User"])]
    assert "bootstrap" in resources["host"]["condition"]
    host = resources["host"]["properties"]["template"]["resources"]
    ingress = host["app"]["properties"]["configuration"]["ingress"]
    assert "if(parameters('release')" in ingress
    assert "'external', reference('gate').outputs.protected.value" in ingress
    assert ingress.endswith("null())]")
    gate = host["gate"]["properties"]["template"]["outputs"]["protected"]["value"]
    assert "fail(" in gate and "excludedPaths" in gate and "openIdIssuer" in gate
    auth = host["auth"]["properties"]
    container = host["app"]["properties"]["template"]["containers"][0]
    env = {entry["name"]: entry["value"] for entry in container["env"]}
    registration = auth["identityProviders"]["azureActiveDirectory"]["registration"]
    assert (
        env["HUB_CLIENT_ID"] == registration["clientId"] == "[parameters('clientId')]"
    )
    assert env["AZURE_TENANT_ID"] == "[tenant().tenantId]"
    assert "AZURE_CLIENT_ID" not in env
    assert ".env, 'HUB_CLIENT_ID', parameters('clientId')" in gate
    assert ".env, 'AZURE_TENANT_ID', tenant().tenantId" in gate
    assert ".env, 'HUB_AUTH_MODE', 'container-apps'" in gate
    assert auth["platform"]["enabled"]
    assert auth["globalValidation"] == {
        "unauthenticatedClientAction": "RedirectToLoginPage",
        "excludedPaths": [],
    }


def test_credential_is_written_once_then_rotated_explicitly():
    graph, vault = Mock(), Mock()
    metadata = {"uniqueName": "example", "passwordCredentials": []}
    graph.get.return_value.json.return_value = metadata
    graph.post.return_value.json.return_value = {
        "secretText": "synthetic",
        "keyId": "example",
    }
    vault.list_properties_of_secrets.return_value = []
    args = (graph, vault, "https://example.org/app", "example", 10)
    ensure_credential(*args, rotate=False)
    vault.set_secret.assert_called_once()
    metadata["passwordCredentials"].append(
        {
            "displayName": SECRET,
            "keyId": "example",
            "endDateTime": (datetime.now(UTC) + timedelta(days=10)).isoformat(),
        }
    )
    with pytest.raises(ValueError, match="reconcile"):
        ensure_credential(*args, rotate=False)
    vault.list_properties_of_secrets.return_value = [
        SimpleNamespace(name=SECRET, tags={"keyId": "example"}, enabled=True)
    ]
    ensure_credential(*args, rotate=False)
    graph.post.assert_called_once()
    ensure_credential(*args, rotate=True)
    assert graph.post.call_count == 2
    assert vault.set_secret.call_count == 2
    vault.get_secret.assert_not_called()
