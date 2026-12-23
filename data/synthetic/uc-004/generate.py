# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["pillow==12.2.0"]
# ///
"""Draw UC-004's invented documents and record the printed spans for evaluation."""

import argparse
import csv
from io import BytesIO, StringIO
from math import ceil, floor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FONTS = ROOT.parents[2] / "src/frontends/hub/node_modules/@fontsource/selawik/files"
INK = "#172B3C"
RULE = "#AABAC4"


def font(size: int, weight: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(
        FONTS / f"selawik-latin-{weight}-normal.woff",
        size,
        layout_engine=ImageFont.Layout.BASIC,
    )


TITLE = font(62, 600)
LABEL = font(46, 400)
VALUE = font(48, 600)
NOTE = font(40, 600)


class Page:
    def __init__(self, code: str, title: str, notice: str, accent: str) -> None:
        self.image = Image.new("RGB", (1200, 800), "white")
        self.draw = ImageDraw.Draw(self.image)
        self.fields: dict[str, tuple[str, int, int, int, int]] = {}
        self.draw.rectangle((0, 0, 1199, 11), fill=accent)
        self.draw.rectangle((64, 56, 159, 135), fill=accent)
        self.text("page", code, 112, 94, NOTE, "mm", "white")
        self.text("title", title, 192, 92, TITLE)
        self.text("notice", notice, 1136, 94, NOTE, "rm", accent)
        self.draw.rectangle((64, 184, 1135, 295), fill="#EDF2F5")
        self.draw.line((600, 202, 600, 278), fill=RULE, width=2)
        self.draw.line((64, 748, 1136, 748), fill=accent, width=4)

    def text(
        self,
        field: str,
        value: str,
        x: int,
        y: int,
        face: ImageFont.FreeTypeFont = LABEL,
        anchor: str = "lm",
        color: str = INK,
    ) -> None:
        self.draw.text((x, y), value, fill=color, font=face, anchor=anchor)
        left, top, right, bottom = self.draw.textbbox(
            (x, y), value, font=face, anchor=anchor
        )
        self.fields[field] = (value, floor(left), floor(top), ceil(right), ceil(bottom))

    def rule(self, y: int, left: int = 64) -> None:
        self.draw.line((left, y, 1136, y), fill=RULE, width=2)


def declaration(
    amount: str | None, label: str = "Wert", split_parcel: int | None = None
) -> Page:
    number = split_parcel or 1
    page = Page(f"D{number}", "Deklaration", "Synthetische Daten", "#175963")
    page.text("parcelLabel", "Paket", 96, 238)
    page.text("parcel", f"P{number}", 260, 238, VALUE)
    page.text("orderLabel", "Bestellung", 648, 238)
    page.text("order", "O1", 920, 238, VALUE)
    page.text("itemLabel", "Inhalt", 96, 384)
    page.text("quantity", "1" if split_parcel else "2", 648, 384, VALUE)
    page.text("item", "Heft" if split_parcel else "Hefte", 696, 384, VALUE)
    page.rule(456)
    page.text("valueLabel", label, 96, 528)
    if amount is None:
        # Draw only the obstruction. There are no digits underneath it.
        page.draw.rectangle((640, 496, 831, 563), fill="#384750")
        for x in range(640, 776, 12):
            page.draw.line((x, 563, x + 56, 496), fill="#56656E", width=4)
        page.fields["value"] = ("", 640, 496, 832, 564)
    else:
        page.text("value", amount, 648, 528, VALUE)
    page.rule(600)
    page.text("shippingLabel", "Versand", 96, 672)
    page.text("shipping", "CHF 0", 648, 672, VALUE)
    return page


def invoice(
    *,
    reordered: bool = False,
    parcels: str = "P1",
    currency: str = "CHF",
    total: int = 80,
) -> Page:
    page = Page("F1", "Facture", "Données fictives", "#254876")
    page.text("orderLabel", "Commande", 96, 238)
    page.text("order", "O1", 384, 238, VALUE)
    page.text("parcelLabel", "Colis", 648, 238)
    page.text("parcel", parcels, 800, 238, VALUE)
    columns = [
        ("quantity", "Quantité", "2"),
        ("item", "Article", "cahiers"),
        ("unitPrice", "Prix unitaire", f"{currency} 40"),
    ]
    if reordered:
        columns.reverse()
    for (field, label, value), (x, anchor) in zip(
        columns, [(96, "lm"), (480, "lm"), (1104, "rm")], strict=True
    ):
        page.text(f"{field}Label", label, x, 356, LABEL, anchor)
        page.text(field, value, x, 464, VALUE, anchor)
    page.rule(410)
    page.rule(524)
    page.text("shippingLabel", "Port", 648, 578)
    page.text("shipping", f"{currency} 0", 1104, 578, VALUE, "rm")
    page.rule(634, 616)
    page.text("totalLabel", "Total", 648, 688, VALUE)
    page.text("total", f"{currency} {total}", 1104, 688, VALUE, "rm")
    return page


def generate(check: bool) -> None:
    pages = {
        "A-D1.png": declaration("CHF 40"),
        "A-F1.png": invoice(),
        "B-D1.png": declaration("CHF 80", "Gesamtwert"),
        "B-F1.png": invoice(reordered=True),
        "C-D1.png": declaration("CHF 40", split_parcel=1),
        "C-D2.png": declaration("CHF 40", split_parcel=2),
        "C-F1.png": invoice(parcels="P1 et P2"),
        "D-D1.png": declaration(None),
        "E-D1.png": declaration("CHF 80"),
        "F-F1.png": invoice(currency="EUR"),
        "G-F1.png": invoice(total=70),
    }
    fields = StringIO()
    writer = csv.writer(fields, lineterminator="\n")
    writer.writerow(["image", "field", "text", "left", "top", "right", "bottom"])
    for filename, page in pages.items():
        buffer = BytesIO()
        page.image.save(buffer, format="PNG")
        output(ROOT / "inputs" / filename, buffer.getvalue(), check)
        for field, span in page.fields.items():
            writer.writerow([filename, field, *span])
    output(ROOT / "expected-fields.csv", fields.getvalue().encode(), check)


def output(path: Path, content: bytes, check: bool) -> None:
    if not check:
        path.write_bytes(content)
    elif not path.is_file() or path.read_bytes() != content:
        raise SystemExit(f"Regenerate UC-004: {path.name} differs from the renderer")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare without writing")
    generate(parser.parse_args().check)
