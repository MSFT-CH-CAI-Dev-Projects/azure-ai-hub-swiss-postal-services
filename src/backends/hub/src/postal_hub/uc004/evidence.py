"""Map the two synthetic form layouts from word geometry, not reading order."""

import re
from dataclasses import dataclass
from decimal import Decimal
from math import isfinite
from typing import Literal

from azure.ai.documentintelligence import models as di
from pydantic import BaseModel, ConfigDict

type FieldName = Literal[
    "order",
    "parcel",
    "quantity",
    "item",
    "valueLabel",
    "value",
    "unitPrice",
    "shipping",
    "total",
]


class Money(BaseModel, frozen=True):
    currency: str
    minor: int


class Reading(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: FieldName
    raw: str | None
    normalized: str | int | Money | None
    polygon: tuple[float, ...] | None
    status: Literal["candidate", "missing", "unreadable", "conflict"]
    simulated: bool = False


def normalize(name: FieldName, text: str) -> str | int | Money | None:
    text = " ".join(text.split())
    if name in {"value", "unitPrice", "shipping", "total"}:
        match = re.fullmatch(r"(CHF|EUR)\s*([0-9]{1,6})(?:[.,]([0-9]{2}))?", text)
        if match:
            return Money(
                currency=match[1], minor=int(match[2]) * 100 + int(match[3] or 0)
            )
        return None
    if name == "quantity":
        return int(text) if re.fullmatch(r"[1-9][0-9]{0,2}", text) else None
    if name == "valueLabel":
        return text if text in {"Wert", "Gesamtwert"} else None
    return text if 0 < len(text) <= 40 else None


@dataclass(frozen=True)
class Word:
    text: str
    start: int
    end: int
    left: float
    top: float
    right: float
    bottom: float

    @property
    def middle(self) -> float:
        return (self.top + self.bottom) / 2


type Row = list[Word]


def _visual_rows(result: di.AnalyzeResult, size: tuple[int, int]) -> list[Row]:
    if len(result.pages) != 1 or result.string_index_type != "unicodeCodePoint":
        raise ValueError("Expected one page and Unicode offsets")
    page = result.pages[0]
    if (
        page.page_number != 1
        or page.unit != "pixel"
        or (page.width, page.height) != size
    ):
        raise ValueError("Wrong source dimensions")
    words = []
    for word in page.words or ():
        polygon = word.polygon
        start = word.span.offset
        end = start + word.span.length
        if (
            not polygon
            or len(polygon) != 8
            or not 0 <= start < end <= len(result.content)
            or result.content[start:end] != word.content
        ):
            raise ValueError("Invalid source span")
        xs = [v / size[0] for v in polygon[::2]]
        ys = [v / size[1] for v in polygon[1::2]]
        if (
            not all(0 <= v <= 1 for v in xs + ys)
            or min(xs) == max(xs)
            or min(ys) == max(ys)
        ):
            raise ValueError("Invalid source polygon")
        words.append(Word(word.content, start, end, min(xs), min(ys), max(xs), max(ys)))

    rows: list[Row] = []
    for token in sorted(words, key=lambda w: w.middle):
        if not rows or token.middle > rows[-1][0].bottom:
            rows.append([])
        rows[-1].append(token)
    return [sorted(row, key=lambda w: w.left) for row in rows]


def _row(rows: list[Row], *labels: str) -> Row:
    matches = [row for row in rows if row[0].text in labels]
    return matches[0] if len(matches) == 1 else []


def _references(row: Row, separator: str) -> tuple[Row, Row]:
    indices = [i for i, word in enumerate(row) if word.text == separator]
    if len(indices) != 1:
        return [], []
    i = indices[0]
    return row[1:i], row[i + 1 :]


def _covered(word: Word, field: di.DocumentField) -> bool:
    return any(
        span.offset <= word.start and word.end <= span.offset + span.length
        for span in field.spans or ()
    )


def _aligned(header: Row, line: Row, label: str) -> Row:
    labels = [w.text for w in header]
    tokens = label.split()
    if header and header[0].bottom < line[0].top and labels.count(tokens[0]) == 1:
        index = labels.index(tokens[0])
        if labels[index : index + len(tokens)] == tokens:
            left, right = header[index].left, header[index + len(tokens) - 1].right
            return [w for w in line if left <= (w.left + w.right) / 2 <= right]
    return []


def _merchandise(
    rows: list[Row], items: list[dict[str, di.DocumentField]]
) -> tuple[Reading, ...]:
    header = _row(rows, "Quantité", "Prix", "Article", "unitaire")
    # A surviving price alone could be the shipping charge or the invoice total.
    descriptions = [item["Description"] for item in items if "Description" in item]
    quantities = [item["Quantity"] for item in items if "Quantity" in item]

    def has_quantity(row: Row) -> bool:
        for word in row:
            value = normalize("quantity", word.text)
            if value is not None and any(
                _covered(word, field) and _agrees(field, "quantity", value)
                for field in quantities
            ):
                return True
        return False

    lines = [
        row
        for row in rows
        if row[0].text not in {"Port", "Total"}
        and (
            _aligned(header, row, "Article")
            or any(_covered(w, field) for field in descriptions for w in row)
            or has_quantity(row)
        )
    ]
    line = lines[0] if len(lines) == 1 else []
    # Other line items, such as a zero shipping charge, say nothing about this row.
    items = [
        item
        for item in items
        if any(_covered(w, field) for field in item.values() for w in line)
    ]

    def column(name: FieldName, key: str, label: str) -> Reading:
        named = tuple(item[key] for item in items if key in item)
        words = [w for w in line if any(_covered(w, f) for f in named)]
        if line:
            words = _aligned(header, line, label) or words
        return _reading(name, words, named)

    return (
        column("quantity", "Quantity", "Quantité"),
        column("item", "Description", "Article"),
        column("unitPrice", "UnitPrice", "Prix unitaire"),
    )


def _agrees(field: di.DocumentField, name: FieldName, value: str | int | Money) -> bool:
    if field.content and normalize(name, field.content) != value:
        return False
    if isinstance(value, Money) and field.value_currency is not None:
        amount = field.value_currency
        return (
            isinstance(amount.amount, (float, int))
            and isfinite(amount.amount)
            and amount.currency_code in (None, value.currency)
            and Decimal(str(amount.amount)) * 100 == value.minor
        )
    if isinstance(value, int) and field.value_number is not None:
        return field.value_number == value
    return field.value_string is None or field.value_string == value


def _reading(
    name: FieldName, words: Row, named: tuple[di.DocumentField, ...] = ()
) -> Reading:
    if not words:
        return Reading(
            name=name,
            raw=None,
            normalized=None,
            polygon=None,
            status="unreadable" if name == "value" else "missing",
        )
    raw = " ".join(w.text for w in words)
    left, top = min(w.left for w in words), min(w.top for w in words)
    right, bottom = max(w.right for w in words), max(w.bottom for w in words)
    polygon = (left, top, right, top, right, bottom, left, bottom)
    value = normalize(name, raw)
    if value is not None and any(
        not _agrees(f, name, value)
        or (f.spans and not all(_covered(w, f) for w in words))
        for f in named
    ):
        return Reading(
            name=name, raw=raw, normalized=None, polygon=polygon, status="conflict"
        )
    return Reading(
        name=name,
        raw=raw,
        normalized=value,
        polygon=polygon,
        status="candidate" if value is not None else "unreadable",
    )


def extract(result: di.AnalyzeResult, size: tuple[int, int]) -> tuple[Reading, ...]:
    rows = _visual_rows(result, size)
    if result.model_id == "prebuilt-layout":
        parcel, order = _references(_row(rows, "Paket"), "Bestellung")
        contents = _row(rows, "Inhalt")
        amount = _row(rows, "Wert", "Gesamtwert")
        return (
            _reading("order", order),
            _reading("parcel", parcel),
            _reading("quantity", contents[1:2]),
            _reading("item", contents[2:]),
            _reading("valueLabel", amount[:1]),
            _reading("value", amount[1:]),
            _reading("shipping", _row(rows, "Versand")[1:]),
        )

    order, parcel = _references(_row(rows, "Commande"), "Colis")
    fields = [doc.fields for doc in result.documents or () if doc.fields]
    items = [
        line.value_object
        for doc in fields
        if "Items" in doc
        for line in doc["Items"].value_array or ()
        if line.value_object
    ]

    return (
        _reading("order", order),
        _reading("parcel", parcel),
        *_merchandise(rows, items),
        _reading("shipping", _row(rows, "Port")[1:]),
        _reading(
            "total",
            _row(rows, "Total")[1:],
            tuple(doc["InvoiceTotal"] for doc in fields if "InvoiceTotal" in doc),
        ),
    )
