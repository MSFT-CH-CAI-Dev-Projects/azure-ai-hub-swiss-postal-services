import csv
import json
from io import BytesIO
from pathlib import Path

import pytest
from azure.ai.documentintelligence import models as di
from uc004_analysis import DocumentAnalysisDouble

from postal_hub.uc004.evidence import extract

FIXTURES = Path(__file__).resolve().parents[4] / "data/synthetic/uc-004"
INPUTS = FIXTURES / "inputs"
MANIFEST = json.loads((INPUTS / "manifest.json").read_text())
CASES = MANIFEST["cases"]
EXPECTED = json.loads((FIXTURES / "expected-outcomes.json").read_text())
with (FIXTURES / "expected-fields.csv").open(encoding="utf-8", newline="") as source:
    SPANS = {(row["image"], row["field"]): row for row in csv.DictReader(source)}


def printed(case: str, page: str) -> dict[str, str]:
    image = CASES[case]["pages"][page]
    return {field: row["text"] for (name, field), row in SPANS.items() if name == image}


def test_manifest_keeps_only_listed_images_and_replay_inputs() -> None:
    assert set(MANIFEST) == {"cases", "pages", "transcripts"}
    assert set(CASES) == set(EXPECTED) == set("ABCDEFG")
    assert set(MANIFEST["pages"]) == {"D1", "D2", "F1"}
    assert set(CASES["E"]["replay"]) == {
        "labelKey",
        "field",
        "reading",
        "repeatDraftAfterCorrection",
    }
    images = {name for case in CASES.values() for name in case["pages"].values()}
    assert images == {name for name, _ in SPANS}
    assert set(MANIFEST["transcripts"]) == images
    assert {path.name for path in INPUTS.iterdir()} == images | {"manifest.json"}

    for case, entry in CASES.items():
        assert set(entry) == ({"pages", "replay"} if case == "E" else {"pages"})
        assert set(entry["pages"]) == (
            {"D1", "D2", "F1"} if case == "C" else {"D1", "F1"}
        )
        for page, name in entry["pages"].items():
            assert name.endswith(f"-{page}.png") and not (INPUTS / name).is_symlink()
            fields = printed(case, page)
            assert fields["page"] == page
            metadata = MANIFEST["pages"][page]
            if page == "F1":
                assert metadata == {"kind": "invoice", "language": "fr"}
                assert fields["notice"] == "Données fictives"
            else:
                assert metadata == {"kind": "declaration", "language": "de"}
                assert fields["notice"] == "Synthetische Daten"


def test_original_transcripts_match_the_printed_pages_in_reading_order() -> None:
    for case, entry in CASES.items():
        for page, image in entry["pages"].items():
            text = MANIFEST["transcripts"][image]
            words = [value or "unleserlich" for value in printed(case, page).values()]
            assert text.replace(".", "").replace(":", "") == " ".join(words)


def test_expected_findings_point_to_visible_regions_of_their_own_pages() -> None:
    for row in SPANS.values():
        assert 0 <= int(row["left"]) < int(row["right"]) <= 1200
        assert 0 <= int(row["top"]) < int(row["bottom"]) <= 800
    for case, result in EXPECTED.items():
        assert result["sources"]
        for source_id in result["sources"]:
            page, field = source_id.split(".")
            text = printed(case, page)[field]
            assert bool(text) == ((case, source_id) != ("D", "D1.value"))
        assert result["draftCalls"] == (1 if case == "A" else 0)
        outcomes = {"A": "clarification", "B": "match"}
        assert result["outcome"] == outcomes.get(case, "manual_review")


def test_reordered_invoice_preserves_arithmetic_but_moves_the_price() -> None:
    invoice = printed("A", "F1")
    assert printed("B", "F1") == invoice
    assert invoice["quantity"] == printed("A", "D1")["quantity"] == "2"
    for case in ("A", "B"):
        declaration = printed(case, "D1")
        for key in ("order", "parcel", "quantity"):
            assert declaration[key] == invoice[key]
        image = CASES[case]["pages"]["F1"]
        price_x = int(SPANS[image, "unitPrice"]["left"])
        quantity_x = int(SPANS[image, "quantity"]["left"])
        assert (price_x > quantity_x) == (case == "A")
        assert EXPECTED[case]["baseline"] == "pass"
        assert declaration["shipping"] == invoice["shipping"] == "CHF 0"
    assert printed("A", "D1")["value"] == invoice["unitPrice"] == "CHF 40"
    assert printed("B", "D1")["value"] == invoice["total"] == "CHF 80"
    assert printed("B", "D1")["valueLabel"] == "Gesamtwert"


def test_split_obscured_and_simulated_readings_are_not_interchangeable() -> None:
    parcels = [printed("C", page)["parcel"] for page in ("D1", "D2")]
    assert len(set(parcels)) == 2
    assert printed("C", "F1")["parcel"] == " et ".join(parcels)
    assert printed("D", "D1")["value"] == ""
    assert printed("D", "F1") == printed("E", "F1") == printed("A", "F1")
    replay = CASES["E"]["replay"]
    assert replay["labelKey"].startswith("simulated")
    assert replay["field"] == "D1.value" and replay["repeatDraftAfterCorrection"]
    assert replay["reading"] == printed("A", "D1")["value"]
    assert printed("E", "D1")["value"] == printed("B", "D1")["value"]
    assert (
        printed("E", "D1")["valueLabel"] == printed("A", "D1")["valueLabel"] == "Wert"
    )


def test_currency_and_arithmetic_conflicts_are_isolated_to_the_invoice() -> None:
    assert printed("F", "D1") == printed("G", "D1") == printed("A", "D1")
    invoice = printed("A", "F1")
    assert printed("F", "F1") == {
        k: v.replace("CHF", "EUR") for k, v in invoice.items()
    }
    invalid = printed("G", "F1")
    assert invalid == {**invoice, "total": "CHF 70"}
    unit = int(invalid["unitPrice"].removeprefix("CHF ")) * 100
    total = int(invalid["total"].removeprefix("CHF ")) * 100
    assert EXPECTED["G"]["printedTotalMinor"] == total
    assert (
        EXPECTED["G"]["calculatedTotalMinor"]
        == unit * int(invalid["quantity"])
        != total
    )


def analyse(case: str, page: str) -> di.AnalyzeResult:
    model = "prebuilt-invoice" if page == "F1" else "prebuilt-layout"
    with (INPUTS / CASES[case]["pages"][page]).open("rb") as source:
        return (
            DocumentAnalysisDouble()
            .begin_analyze_document(model, source, string_index_type="unicodeCodePoint")
            .result()
        )


@pytest.mark.parametrize("case", ["A", "B"])
@pytest.mark.parametrize("page", ["D1", "F1"])
def test_analysis_locates_printed_fields_but_misreads_the_order(
    case: str, page: str
) -> None:
    result = analyse(case, page)
    image = CASES[case]["pages"][page]
    expected = printed(case, page)
    readings: dict[str, list[str]] = {field: [] for field in expected}
    words = result.pages[0].words
    assert words
    for word in words:
        start = word.span.offset
        assert result.content[start : start + word.span.length] == word.content
        polygon = word.polygon
        assert polygon and len(polygon) == 8
        x, y = sum(polygon[::2]) / 4, sum(polygon[1::2]) / 4
        (field,) = [
            name
            for name in expected
            if int(SPANS[image, name]["left"]) <= x < int(SPANS[image, name]["right"])
            and int(SPANS[image, name]["top"]) <= y < int(SPANS[image, name]["bottom"])
        ]
        readings[field].append(word.content)
    assert readings["order"]
    assert {k for k, v in readings.items() if " ".join(v) != expected[k]} == {"order"}
    if page == "D1":
        assert bool(result.tables) == (case == "A")
        assert result.pages[0].lines
        lines = {line.content for line in result.pages[0].lines}
        assert {expected["valueLabel"], expected["value"]} <= lines
    else:
        assert result.tables
        cells = result.tables[0].cells
        columns = {cell.content: cell.column_index for cell in cells}
        assert columns[expected["unitPriceLabel"]] == columns[expected["unitPrice"]]
        assert (columns[expected["quantity"]] < columns[expected["unitPrice"]]) == (
            case == "A"
        )


@pytest.mark.parametrize("case", ["A", "B"])
def test_invoice_double_distinguishes_a_typed_total_from_an_unverified_price(
    case: str,
) -> None:
    invoice = analyse(case, "F1")
    assert invoice.documents
    fields = invoice.documents[0].fields
    assert fields
    total = fields["InvoiceTotal"]
    assert total.value_currency and total.value_currency.currency_code == "CHF"
    assert total.value_currency.amount == 80
    assert total.spans and total.bounding_regions
    span = total.spans[0]
    assert (
        invoice.content[span.offset : span.offset + span.length]
        == printed(case, "F1")["total"]
    )
    assert total.bounding_regions[0].page_number == 1
    items = fields["Items"].value_array
    assert items and all("UnitPrice" not in (item.value_object or {}) for item in items)
    first = items[0].value_object
    if case == "A":
        assert len(items) == 2 and first
        assert first["Quantity"].value_number == 2
        assert first["Description"].value_string == printed(case, "F1")["item"]
        assert first["Amount"].content == printed(case, "F1")["unitPrice"]
    else:
        assert len(items) == 1 and not first


def test_analysis_double_rejects_wrong_model_and_non_page_inputs() -> None:
    for data in (
        (INPUTS / "A-D1.png").read_bytes(),
        (INPUTS / "manifest.json").read_bytes(),
    ):
        with pytest.raises(ValueError, match="matching analysis model"):
            DocumentAnalysisDouble().begin_analyze_document(
                "prebuilt-invoice", BytesIO(data), string_index_type="unicodeCodePoint"
            )


def test_named_total_disagreement_and_missing_header_prevent_inference() -> None:
    invoice = analyse("A", "F1")
    assert invoice.documents and invoice.documents[0].fields
    total = invoice.documents[0].fields["InvoiceTotal"].value_currency
    assert total
    total.amount = 70
    words = invoice.pages[0].words
    assert words
    invoice.pages[0].words = [
        w for w in words if w.content not in {"Quantité", "Article", "unitaire"}
    ]
    readings = {f.name: f for f in extract(invoice, (1200, 800))}
    assert readings["quantity"].normalized == 2
    assert readings["item"].raw == "cahiers"
    assert readings["unitPrice"].status == "missing"
    assert readings["total"].status == "conflict"
    assert readings["total"].raw == "CHF 80"
    assert readings["total"].normalized is readings["unitPrice"].normalized is None


def test_named_quantity_with_printed_span_survives_missing_description() -> None:
    invoice = analyse("A", "F1")
    words = invoice.pages[0].words
    assert words
    invoice.pages[0].words = [word for word in words if word.content != "cahiers"]
    fields = {f.name: f for f in extract(invoice, (1200, 800))}
    assert fields["quantity"].normalized == 2 and fields["quantity"].polygon
    assert fields["item"].status == "missing"


def test_shipping_without_its_label_is_not_a_merchandise_row() -> None:
    invoice = analyse("A", "F1")
    words = invoice.pages[0].words
    assert words
    invoice.pages[0].words = [
        w
        for w in words
        if w.polygon and not 440 <= w.polygon[1] < 500 and w.content != "Port"
    ]
    readings = {f.name: f for f in extract(invoice, (1200, 800))}
    assert readings["unitPrice"].status == "missing"
    assert readings["shipping"].status == "missing"


def test_incomplete_typed_currency_does_not_confirm_the_printed_total() -> None:
    invoice = analyse("B", "F1")
    assert invoice.documents and invoice.documents[0].fields
    field = invoice.documents[0].fields["InvoiceTotal"]
    field.value_currency = di.CurrencyValue({"currencyCode": "CHF"})
    total = next(f for f in extract(invoice, (1200, 800)) if f.name == "total")
    assert total.status == "conflict" and total.normalized is None


def test_highlights_land_on_the_printed_fields_across_all_layouts() -> None:
    for case, entry in CASES.items():
        for page, image in entry["pages"].items():
            for field in extract(analyse(case, page), (1200, 800)):
                expected = SPANS[image, field.name]
                if not expected["text"]:
                    assert field.raw is None and field.polygon is None
                    continue
                assert field.polygon
                x = sum(field.polygon[::2]) * 1200 / 4
                y = sum(field.polygon[1::2]) * 800 / 4
                assert int(expected["left"]) <= x < int(expected["right"])
                assert int(expected["top"]) <= y < int(expected["bottom"])
                if field.name != "order":
                    assert field.raw == expected["text"]


def test_geometry_and_character_spans_must_reference_the_supplied_image() -> None:
    invoice = analyse("B", "F1")
    words = invoice.pages[0].words
    assert words
    with pytest.raises(ValueError, match="dimensions"):
        extract(invoice, (800, 1200))
    words[0].polygon = [-1.0, 0, 1, 0, 1, 1, 0, 1]
    with pytest.raises(ValueError, match="polygon"):
        extract(invoice, (1200, 800))
    words[0].span.offset = 1
    with pytest.raises(ValueError, match="span"):
        extract(invoice, (1200, 800))
