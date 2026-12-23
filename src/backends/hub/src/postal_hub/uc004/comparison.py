"""Deterministic checks on the reviewed originals, independent of drafting."""

import re
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from postal_hub.uc004.documents import Analysis, Context
from postal_hub.uc004.evidence import Money, normalize


class FieldReview(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)

    source: str = Field(max_length=32)
    original: str | None = Field(max_length=512)
    correction: str | None = Field(max_length=40)
    confirmed: bool


class ReviewRequest(Context):
    evidenceId: str = Field(pattern=r"^[0-9a-f]{64}$")
    analysisRevision: int = Field(ge=0)
    fields: list[FieldReview] = Field(min_length=1, max_length=21)

    @model_validator(mode="after")
    def check_revision_and_sources(self) -> Self:
        if self.revision <= self.analysisRevision:
            raise ValueError("Review must follow analysis")
        if len({f.source for f in self.fields}) != len(self.fields):
            raise ValueError("Duplicate source")
        return self


class Calculation(BaseModel, frozen=True):
    quantity: int
    unitPrice: Money
    printedTotal: Money
    calculatedTotal: Money


type Reason = Literal[
    "unavailable",
    "unreadable_value",
    "unconfirmed",
    "simulated_reading",
    "missing_allocation",
    "order_mismatch",
    "parcel_mismatch",
    "item_mismatch",
    "quantity_mismatch",
    "currency_mismatch",
    "nonzero_shipping",
    "inconsistent_invoice",
    "explicit_total",
    "ambiguous_label_after_correction",
    "unit_or_total",
    "value_mismatch",
]


class Finding(BaseModel):
    baseline: Literal["incomplete", "pass", "fail"]
    outcome: Literal["manual_review", "match", "clarification"]
    reason: Reason
    sources: list[str]
    calculation: Calculation | None


class StaleEvidence(Exception):
    pass


def _reviewed_fields(
    analysis: Analysis, request: ReviewRequest
) -> dict[str, str | int | Money] | Finding:
    if analysis.case != request.case or analysis.evidenceId != request.evidenceId:
        raise StaleEvidence
    originals = {
        f"{page.id}.{field.name}": field
        for page in analysis.pages
        for field in page.fields
    }
    edits = {field.source: field for field in request.fields}
    if edits.keys() != originals.keys():
        raise ValueError("Expected every original field exactly once")

    missing, pending, simulated = [], [], []
    values: dict[str, str | int | Money] = {}
    for source, field in originals.items():
        edit = edits[source]
        if field.raw != edit.original:
            raise StaleEvidence
        if field.status != "candidate" or not field.polygon or field.normalized is None:
            if edit.correction is not None or edit.confirmed:
                raise ValueError("Cannot replace unavailable evidence")
            missing.append(source)
            continue
        value = field.normalized
        if edit.correction is not None:
            corrected = normalize(field.name, edit.correction)
            if corrected is None:
                raise ValueError("Invalid correction")
            value = corrected
        if field.simulated and value == field.normalized:
            simulated.append(source)
        if not edit.confirmed:
            pending.append(source)
        values[source] = value

    def incomplete(reason: Reason, sources: list[str]) -> Finding:
        return Finding(
            baseline="incomplete",
            outcome="manual_review",
            reason=reason,
            sources=sources,
            calculation=None,
        )

    if missing:
        if "D1.value" in missing and originals["D1.value"].status == "unreadable":
            return incomplete("unreadable_value", ["D1.value"])
        return incomplete("unavailable", missing)
    if simulated:
        return incomplete("simulated_reading", simulated)
    if pending:
        return incomplete("unconfirmed", pending)
    return values


def compare(analysis: Analysis, request: ReviewRequest) -> Finding:
    values = _reviewed_fields(analysis, request)
    if isinstance(values, Finding):
        return values

    def money(source: str) -> Money:
        amount = values[source]
        if not isinstance(amount, Money):
            raise TypeError("Expected an amount")
        return amount

    declared, postage = money("D1.value"), money("D1.shipping")
    unit, shipping, total = (
        money("F1.unitPrice"),
        money("F1.shipping"),
        money("F1.total"),
    )
    quantity = values["F1.quantity"]
    if not isinstance(quantity, int):
        raise TypeError("Expected a quantity")

    # The form checks only completeness and the invoice, not the parcel's scope.
    calculated = quantity * unit.minor
    arithmetic = (
        unit.currency == shipping.currency == total.currency
        and shipping.minor == 0
        and calculated == total.minor
    )
    calculation: Calculation | None = None

    def finding(
        reason: Reason,
        sources: list[str],
        outcome: Literal["manual_review", "match", "clarification"] = "manual_review",
    ) -> Finding:
        return Finding(
            baseline="pass" if arithmetic else "fail",
            outcome=outcome,
            reason=reason,
            sources=sources,
            calculation=calculation,
        )

    if "D2.parcel" in values:
        return finding(
            "missing_allocation", ["D1.parcel", "D2.parcel", "F1.parcel", "F1.order"]
        )
    for key in ("order", "parcel"):
        left, right = f"D1.{key}", f"F1.{key}"
        reference = values[left]
        if (
            reference != values[right]
            or not isinstance(reference, str)
            or not re.fullmatch(r"[A-Z][0-9]+", reference)
        ):
            return finding(
                "order_mismatch" if key == "order" else "parcel_mismatch", [left, right]
            )
    if values["D1.item"] not in ("Heft", "Hefte") or values["F1.item"] not in (
        "cahier",
        "cahiers",
    ):
        return finding("item_mismatch", ["D1.item", "F1.item"])
    if values["D1.quantity"] != quantity:
        return finding("quantity_mismatch", ["D1.quantity", "F1.quantity"])
    if any(m.currency != "CHF" for m in (declared, postage, unit, shipping, total)):
        sources = ["D1.value"]
        if postage.currency != "CHF":
            sources.append("D1.shipping")
        return finding(
            "currency_mismatch", [*sources, "F1.unitPrice", "F1.shipping", "F1.total"]
        )
    if postage.minor or shipping.minor:
        return finding("nonzero_shipping", ["D1.shipping", "F1.shipping"])
    calculation = Calculation(
        quantity=quantity,
        unitPrice=unit,
        printedTotal=total,
        calculatedTotal=Money(currency=unit.currency, minor=calculated),
    )
    if not arithmetic:
        return finding(
            "inconsistent_invoice",
            ["F1.quantity", "F1.unitPrice", "F1.shipping", "F1.total"],
        )

    amounts = ["D1.valueLabel", "D1.value", "F1.total"]
    if declared == total:
        if values["D1.valueLabel"] == "Gesamtwert":
            return finding("explicit_total", amounts, "match")
        return finding("ambiguous_label_after_correction", amounts)
    prices = [
        "D1.valueLabel",
        "D1.value",
        "D1.quantity",
        "F1.quantity",
        "F1.unitPrice",
        "F1.total",
    ]
    if values["D1.valueLabel"] == "Wert" and quantity > 1 and declared == unit:
        return finding("unit_or_total", prices, "clarification")
    return finding("value_mismatch", prices)
