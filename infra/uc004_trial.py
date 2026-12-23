"""Read-only gates for the one-off UC-004 regional trial."""

import json
import re
from collections.abc import Callable, Mapping
from decimal import Decimal
from urllib.parse import parse_qs, urlencode
from urllib.request import urlopen
from uuid import UUID, uuid5

PHASE = "uc-004-trial"
GUID = r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}"
MODEL = {"format": "OpenAI", "name": "gpt-5.1", "version": "2025-11-13"}
CAPACITY = 10
ARM = "https://management.azure.com/subscriptions/{subscriptionId}/providers/"
OPENAI_USER = "5e0bd9bd-7b93-4f28-af87-19fc36ad61bd"
ARM_NAMESPACE = UUID("11fb06fb-712d-4ddd-98c7-e71bbd588830")


def positive_price(value: object) -> Decimal:
    if not isinstance(value, (int, float, Decimal)) or isinstance(value, bool):
        raise TypeError("Expected a numeric consumption price")
    rate = Decimal(str(value))
    if not rate.is_finite() or rate <= 0:
        raise ValueError("Expected a positive consumption price")
    return rate


def page_rate(location: str, currency: str) -> Decimal:
    meter = "S0 Pre-built Pages"
    params = urlencode(
        {
            "currencyCode": f"'{currency}'",
            "$filter": f"armRegionName eq '{location}' and "
            f"productName eq 'Azure Document Intelligence' and meterName eq '{meter}'",
        }
    )
    with urlopen(
        f"https://prices.azure.com/api/retail/prices?{params}", timeout=20
    ) as r:
        result = json.load(r, parse_float=Decimal)
    (row,) = result["Items"]
    if (
        result["NextPageLink"]
        or row["armRegionName"] != location
        or row["productName"] != "Azure Document Intelligence"
        or row["meterName"] != meter
        or row["currencyCode"] != currency
        or row["unitOfMeasure"] != "1K"
        or row["type"] != "Consumption"
        or row["tierMinimumUnits"] != 0
    ):
        raise ValueError("Unverified trial page rate")
    return positive_price(row["retailPrice"])


def check_prices_and_capacity(env: Mapping[str, str], run: Callable) -> None:
    location = env["AZURE_LOCATION"]
    base = f"{ARM}Microsoft.CognitiveServices/locations/{location}/"

    def get(path: str):
        url = base + path
        route, _, query = url.partition("?")
        expected = route.format(subscriptionId=env["AZURE_SUBSCRIPTION_ID"])
        seen = set()
        while url not in seen:
            seen.add(url)
            page = run("az", "rest", "-m", "get", "-u", url, "-o", "json")
            yield from page["value"]
            if not page.get("nextLink"):
                return
            # Keep the same ARM endpoint, subscription placeholder and model filters.
            target, _, params = page["nextLink"].partition("?")
            if target.lower() != expected.lower() or not (
                parse_qs(query).items() <= parse_qs(params).items()
            ):
                raise ValueError("Unexpected regional listing continuation")
            url = f"{route}?{params}"
        raise ValueError("Repeated regional listing continuation")

    (model,) = [
        row["model"]
        for row in get("models?api-version=2026-11-01")
        if row["kind"] == "OpenAI"
        and row["skuName"] == "S0"
        and MODEL.items() <= row["model"].items()
    ]
    (sku,) = [s for s in model["skus"] if s["name"] == "Standard"]
    (usage,) = [
        u
        for u in get("usages?api-version=2024-10-01")
        if u["name"]["value"] == sku["usageName"]
    ]
    (available,) = [
        row["properties"]["availableCapacity"]
        for row in get(
            "modelCapacities?api-version=2024-10-01&"
            + urlencode(
                {
                    "modelFormat": MODEL["format"],
                    "modelName": MODEL["name"],
                    "modelVersion": MODEL["version"],
                }
            )
        )
        if row["properties"]["skuName"] == "Standard"
    ]
    if min(available, usage["limit"] - usage["currentValue"]) < CAPACITY:
        raise ValueError("Insufficient regional capacity or quota")

    # Use the selected SKU's own offerings. A local account can also list global meters.
    offers = {
        c["offeringId"]: c["name"] for c in sku["costs"] if c["unit"] == "1M Tokens"
    }
    if len(sku["costs"]) != 3 or sorted(offers.values()) != [
        "CachedContextToken",
        "GeneratedToken",
        "NoCachedContextToken",
    ]:
        raise ValueError("Missing regional token offers")
    quotes = run(
        "az",
        "rest",
        "-m",
        "post",
        "-u",
        ARM + "Microsoft.CostManagement/fetchPrices?api-version=2023-04-01-preview",
        "--body",
        json.dumps({"location": location, "ids": list(offers)}),
        "-o",
        "json",
    )
    chf = page_rate(location, "CHF")
    conversion = {"CHF": Decimal(1), "USD": chf / page_rate(location, "USD")}
    if len(quotes) != len(offers) or {q["id"] for q in quotes} != offers.keys():
        raise ValueError("Incomplete regional price quote")
    rates = {}
    for quote in quotes:
        (price,) = quote["prices"]
        if (
            quote.get("error")
            or quote["unitOfMeasure"] != "1M"
            or quote["billingCurrency"] not in conversion
            or price["type"] != "Consumption"
            or price["tierMinimumUnits"] != 0
            or price["includedQuantity"] != 0
        ):
            raise ValueError("Unverified regional token price")
        rate = max(
            positive_price(price.get("unitPriceinBillingCurrency")),
            positive_price(price.get("unitEffectivePriceInBillingCurrency")),
        )
        rates[offers[quote["id"]]] = rate * conversion[quote["billingCurrency"]]
    prompt = max(rates["CachedContextToken"], rates["NoCachedContextToken"])
    tokens = (4096 * prompt + 512 * rates["GeneratedToken"]) / 1_000_000
    if 4 * chf / 1000 + tokens + Decimal("0.05") >= 1:
        raise ValueError("Estimated trial cost including margin must be below CHF 1")


def assignment_id(scope: str, principal: str, role: str) -> str:
    # ARM masks secure principal IDs. Independently verify getRoleAssignmentName().
    key = "-".join((scope, principal, role.rsplit("/", 1)[1])).lower()
    return f"{scope}/providers/microsoft.authorization/roleassignments/{uuid5(ARM_NAMESPACE, key)}"


def check_preview(preview: dict, env: Mapping[str, str], group: str) -> None:
    changes = preview["changes"]
    resources = {c["resourceId"].lower(): c["after"] for c in changes}
    if (
        len(resources) != 8
        or len(changes) != 8
        or any(c["changeType"] != "Create" for c in changes)
        or any(r["id"].lower() != rid for rid, r in resources.items())
    ):
        raise ValueError("Expected a complete, create-only AI trial preview")
    subscription = f"/subscriptions/{env['AZURE_SUBSCRIPTION_ID']}".lower()
    root = f"{subscription}/resourcegroups/{group}"
    tags = {"azd-env-name": env["AZURE_ENV_NAME"]}
    if (
        resources[root]["tags"] != tags
        or resources[root]["location"] != env["AZURE_LOCATION"]
    ):
        raise ValueError("Unexpected trial group")

    def find(prefix: str, pattern: str = GUID) -> str:
        (match,) = [
            rid for rid in resources if re.fullmatch(re.escape(prefix) + pattern, rid)
        ]
        return match

    budget_id = find(
        root + "/providers/microsoft.consumption/budgets/budget-", "[a-z0-9]{13}"
    )
    token = budget_id[-13:]
    budget = resources[budget_id]["properties"]
    alerts = (
        f"{subscription}/resourceGroups/{env['HUB_ALERTS_RESOURCE_GROUP']}"
        f"/providers/Microsoft.Insights/actionGroups/{env['HUB_ALERTS_NAME']}"
    )
    if (
        budget["amount"] != 1
        or budget["category"] != "Cost"
        or budget["timeGrain"] != "Monthly"
        or budget["timePeriod"] != {"startDate": env["HUB_BUDGET_START"]}
        or len(budget["notifications"]) != 2
    ):
        raise ValueError("Unexpected trial budget")
    # What-if omits empty arrays, including contactEmails and virtualNetworkRules.
    for threshold in (80, 100):
        notification = budget["notifications"][f"actual-{threshold}"]
        if {"contactEmails": [], **notification} != {
            "enabled": True,
            "operator": "GreaterThanOrEqualTo",
            "threshold": threshold,
            "thresholdType": "Actual",
            "contactGroups": [alerts],
            "contactEmails": [],
            "contactRoles": ["Owner"],
        }:
            raise ValueError("Unexpected trial budget recipients or thresholds")

    roles = "/providers/microsoft.authorization/roledefinitions/"
    role_id = find(root + roles)
    role = resources[role_id]["properties"]
    action = "Microsoft.CognitiveServices/accounts/FormRecognizer/documentmodels"
    (permission,) = role["permissions"]
    if (
        role["type"] != "CustomRole"
        or [scope.lower() for scope in role["assignableScopes"]] != [root]
        or {"actions": [], **permission}
        != {
            "actions": [],
            "dataActions": [
                f"{action}:analyze/action",
                f"{action}/analyzeresults/read",
            ],
        }
    ):
        raise ValueError("Unexpected analysis permissions")

    accounts = root + "/providers/microsoft.cognitiveservices/accounts/"
    for prefix, kind, grant in (
        ("docs", "FormRecognizer", role_id),
        ("draft", "OpenAI", subscription + roles + OPENAI_USER),
    ):
        name = f"{prefix}-{token}"
        scope = accounts + name
        account = resources[scope]
        settings = {
            "customSubDomainName": name,
            "disableLocalAuth": True,
            "a365LoggingEnabled": False,
            "restrictOutboundNetworkAccess": True,
            "publicNetworkAccess": "Enabled",
            "networkAcls": {
                "defaultAction": "Deny",
                "ipRules": [{"value": env["HUB_TRIAL_CLIENT_IPV4"]}],
                "virtualNetworkRules": [],
            },
        }
        if kind == "OpenAI":
            settings["storedCompletionsDisabled"] = True
            settings["networkAcls"]["bypass"] = "None"
        actual = account["properties"]
        acl = {"virtualNetworkRules": [], **actual["networkAcls"]}
        if (
            account["tags"] != tags
            or account["location"] != env["AZURE_LOCATION"]
            or account["kind"] != kind
            or account["sku"] != {"name": "S0"}
            or "identity" in account
            or {**actual, "networkAcls": acl} != settings
        ):
            raise ValueError("Unexpected account or network settings")
        principal = env["HUB_TRIAL_PRINCIPAL_ID"]
        assignment = assignment_id(scope, principal, grant)
        access = resources.get(assignment, {}).get("properties", {})
        if (
            access.get("principalType", "User") != "User"
            or access.get("principalId") not in {principal, "*******"}
            or access["roleDefinitionId"].lower() != grant
        ):
            raise ValueError("Unexpected trial access")

    deployment = resources[f"{accounts}draft-{token}/deployments/question-{token}"]
    if (
        deployment["sku"] != {"name": "Standard", "capacity": CAPACITY}
        or deployment["tags"] != tags
        or deployment["properties"]
        != {
            "model": MODEL,
            "versionUpgradeOption": "NoAutoUpgrade",
            "serviceTier": "Default",
        }
    ):
        raise ValueError("Unexpected deployment or processing boundary")
