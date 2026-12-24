"""Test-only, deliberately imperfect Document Intelligence responses."""

import csv
import re
from concurrent.futures import Future
from pathlib import Path
from typing import IO

from azure.ai.documentintelligence import models as di

FIXTURES = Path(__file__).resolve().parents[4] / "data/synthetic/uc-004"
MODELS = {"prebuilt-layout": ("D1", "D2"), "prebuilt-invoice": ("F1",)}


def _box(left: float, top: float, right: float, bottom: float) -> list[float]:
    return [left, top, right, top, right, bottom, left, bottom]


def _region(line: di.DocumentLine) -> di.BoundingRegion:
    assert line.polygon is not None
    return di.BoundingRegion(page_number=1, polygon=line.polygon)


def _invoice(
    case: str, lines: dict[str, di.DocumentLine]
) -> dict[str, di.DocumentField]:
    def field(key: str, kind: str) -> di.DocumentField:
        line = lines[key]
        value = di.DocumentField(
            type=kind,
            content=line.content,
            spans=line.spans,
            bounding_regions=[_region(line)],
            confidence=0.89,
        )
        if kind == "currency":
            code, amount = line.content.split()
            value.value_currency = di.CurrencyValue(
                amount=int(amount), currency_code=code, currency_symbol=code
            )
        elif kind == "number":
            value.value_number = int(line.content)
        else:
            value.value_string = line.content
        return value

    # An Amount at the price location is not a named UnitPrice. Omit unknown fields.
    items = [di.DocumentField(type="object", value_object={})]
    if case in ("A", "F"):
        items.insert(
            0,
            di.DocumentField(
                type="object",
                value_object={
                    "Description": field("item", "string"),
                    "Quantity": field("quantity", "number"),
                    "Amount": field("price", "currency"),
                },
            ),
        )
    if case == "F":
        # Live analysis can also list the zero shipping row as a described item.
        items.append(
            di.DocumentField(
                type="object",
                value_object={
                    "Description": field("shippingLabel", "string"),
                    "Amount": field("shipping", "currency"),
                },
            )
        )
    return {
        "Items": di.DocumentField(type="array", value_array=items),
        "InvoiceTotal": field("total", "currency"),
    }


def _analysis(case: str, model: str, page: str) -> di.AnalyzeResult:
    content = ""
    lines: dict[str, di.DocumentLine] = {}
    words = []
    cells = []
    with (FIXTURES / "analysis-lines.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            if case not in row["cases"] or row["page"] != page:
                continue
            text = row["text"]
            left, top, right, bottom = (
                int(row[k]) for k in ("left", "top", "right", "bottom")
            )
            offset = len(content)
            content += text + "\n"
            line = di.DocumentLine(
                content=text,
                polygon=_box(left, top, right, bottom),
                spans=[di.DocumentSpan(offset=offset, length=len(text))],
            )
            lines[row["line"]] = line
            if row["tableRow"] and (page == "F1" or case == "A"):
                cells.append(
                    di.DocumentTableCell(
                        row_index=int(row["tableRow"]),
                        column_index=int(row["tableColumn"]),
                        content=text,
                        spans=line.spans,
                        bounding_regions=[_region(line)],
                    )
                )
            step = (right - left) / len(text)
            for match in re.finditer(r"\S+", text):
                words.append(
                    di.DocumentWord(
                        content=match.group(),
                        confidence=0.93,
                        span=di.DocumentSpan(
                            offset=offset + match.start(), length=len(match.group())
                        ),
                        polygon=_box(
                            left + step * match.start(),
                            top,
                            left + step * match.end(),
                            bottom,
                        ),
                    )
                )
    content = content.rstrip("\n")
    spans = [di.DocumentSpan(offset=0, length=len(content))]
    result = di.AnalyzeResult(
        api_version="2024-11-30",
        model_id=model,
        string_index_type="unicodeCodePoint",
        content=content,
        pages=[
            di.DocumentPage(
                page_number=1,
                unit="pixel",
                width=1200,
                height=800,
                spans=spans,
                words=words,
                lines=list(lines.values()),
            )
        ],
    )
    if cells:
        result.tables = [
            di.DocumentTable(
                row_count=1 + max(cell.row_index for cell in cells),
                column_count=1 + max(cell.column_index for cell in cells),
                cells=cells,
                spans=[span for cell in cells for span in cell.spans],
            )
        ]
    if page == "F1":
        result.documents = [
            di.AnalyzedDocument(
                doc_type="invoice",
                fields=_invoice(case, lines),
                spans=spans,
                confidence=0.9,
            )
        ]
    return result


class DocumentAnalysisDouble:
    def __init__(self) -> None:
        self.calls: list[str] = []

    def begin_analyze_document(
        self,
        model_id: str,
        body: IO[bytes],
        *,
        string_index_type: str,
        **kwargs: object,
    ) -> Future[di.AnalyzeResult]:
        if string_index_type != "unicodeCodePoint":
            raise ValueError("Expected Unicode code point offsets")
        data = body.read()
        for page in MODELS.get(model_id, ()):
            for path in (FIXTURES / "inputs").glob(f"?-{page}.png"):
                if data == path.read_bytes():
                    self.calls.append(path.stem)
                    poller: Future[di.AnalyzeResult] = Future()
                    poller.set_result(_analysis(path.name[0], model_id, page))
                    return poller
        raise ValueError("Expected an original page and its matching analysis model")
