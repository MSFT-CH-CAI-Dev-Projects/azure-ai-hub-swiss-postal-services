"""Offline deployment checks. Never call a live directory, vault or subscription."""

import json
import subprocess
from os.path import relpath

import pytest

from preflight import INFRA, approved_location, check_context, check_preview, validate
from prepare import prepare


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
    graph = [
        {"code": "ExtensibleResourceNotSupported", "level": "Warning", "target": t}
        for t in ("registration", "principal")
    ]
    preview = {"status": "Succeeded", "changes": [item, managed], "diagnostics": graph}
    check_preview(preview, group)
    for override in (
        {"resourceId": "/resourceGroups/rg-other/providers/example/app"},
        {"after": {"properties": {"infrastructureResourceGroup": "ME_other"}}},
        {"after": {"location": "other"}},
        {"changeType": "Ignore"},
        {"changeType": "Delete"},
    ):
        with pytest.raises(ValueError):
            check_preview({**preview, "changes": [item, {**item, **override}]}, group)
    for invalid in (
        {"changes": []},
        {"status": "Failed"},
        {"diagnostics": ["incomplete"]},
        {"diagnostics": [{**graph[0], "target": "other"}]},
        {"diagnostics": [{**graph[0], "level": "Error"}]},
        {"potentialChanges": [item]},
    ):
        with pytest.raises(ValueError):
            check_preview({**preview, **invalid}, group)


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


def test_sign_in_needs_no_client_secret_or_vault():
    template = compiled()
    foundation = template["resources"]["foundation"]["properties"]["template"]
    assert {"pull", "registry", "environment"} <= set(foundation["resources"])
    assert not {"vault", "secretReader"} & set(foundation["resources"])
    resources = template["resources"]
    web = resources["registration"]["properties"]["web"]
    assert web["implicitGrantSettings"] == {
        "enableAccessTokenIssuance": False,
        "enableIdTokenIssuance": True,
    }
    host = resources["host"]["properties"]["template"]["resources"]
    configuration = host["app"]["properties"]["configuration"]
    assert "secrets" not in configuration
    registration = host["auth"]["properties"]["identityProviders"]
    assert (
        "clientSecretSettingName"
        not in registration["azureActiveDirectory"]["registration"]
    )
    gate = host["gate"]["properties"]["template"]["outputs"]["protected"]["value"]
    assert "clientSecretSettingName" in gate and "'secrets'" in gate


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
    registration = auth["identityProviders"]["azureActiveDirectory"]["registration"]
    assert registration["clientId"] == "[parameters('clientId')]"
    assert ".env, 'HUB_CLIENT_ID', parameters('clientId')" in gate
    assert ".env, 'AZURE_TENANT_ID', tenant().tenantId" in gate
    assert ".env, 'HUB_AUTH_MODE', 'container-apps'" in gate
    assert auth["platform"]["enabled"]
    assert auth["globalValidation"] == {
        "unauthenticatedClientAction": "RedirectToLoginPage",
        "excludedPaths": [],
    }


def host_settings(tmp_path, uc004=""):
    params = tmp_path / "host.bicepparam"
    params.write_text(
        f"using '{relpath(INFRA / 'host.bicep', tmp_path)}'\n"
        "param appName = 'hub-abcdefghijklm'\n"
        "param location = 'testregion'\n"
        "param tags = {}\n"
        "param origin = 'https://hub.example'\n"
        "param clientId = 'client'\n"
        "param environmentId = 'environment'\n"
        "param registry = 'hubabcdefghijklm.azurecr.io'\n"
        "param pullIdentity = 'pull'\n"
        f"param digest = 'sha256:{'a' * 64}'\n"
        "param release = false\n" + uc004
    )
    subprocess.run(["bicep", "snapshot", params], check=True)
    snapshot = json.loads(params.with_suffix(".snapshot.json").read_text())
    assert not snapshot["diagnostics"]
    (app,) = [
        r
        for r in snapshot["predictedResources"]
        if r["type"] == "Microsoft.App/containerApps"
    ]
    (container,) = app["properties"]["template"]["containers"]
    return {entry["name"]: entry["value"] for entry in container["env"]}


def test_host_identity_settings_and_optional_ai_endpoints(tmp_path):
    env = host_settings(tmp_path)
    assert env == {
        "HUB_AUTH_MODE": "container-apps",
        "HUB_CLIENT_ID": "client",
        "HUB_ORIGIN": "https://hub.example",
        "AZURE_TENANT_ID": "[tenant().tenantId]",
    }
    env = host_settings(
        tmp_path,
        "param uc004 = { documentEndpoint: 'https://d.example/', "
        "draftingEndpoint: 'https://o.example/', deployment: 'question' }\n",
    )
    assert "AZURE_CLIENT_ID" not in env
    assert env["UC004_DOCUMENT_ENDPOINT"] == "https://d.example/"
    assert env["UC004_DRAFT_ENDPOINT"] == "https://o.example/"
    assert env["UC004_DRAFT_DEPLOYMENT"] == "question"


def test_prepare_builds_only_before_staging_for_this_environment(env, monkeypatch):
    env["HUB_REGISTRY"] = "hubabcdefghijklm.azurecr.io"
    published = []
    monkeypatch.setattr("prepare.check_context", lambda _: "rg-post-hub-demo1")
    monkeypatch.setattr("prepare.run_json", lambda *args: "demo1")
    monkeypatch.setattr(
        "prepare.publish", lambda registry: published.append(registry) or "sha"
    )
    prepare(env)
    assert published == ["hubabcdefghijklm"]
    with pytest.raises(ValueError, match="staging"):
        prepare({**env, "HUB_PHASE": "stage"})
    with pytest.raises(ValueError, match="registry"):
        prepare({**env, "HUB_REGISTRY": "other.azurecr.io"})
    monkeypatch.setattr("prepare.run_json", lambda *args: "other")
    with pytest.raises(ValueError, match="match"):
        prepare(env)
    assert published == ["hubabcdefghijklm"]
