# UC-004: Import declaration pages

These are original, fictional documents for the `service` perspective of [UC-004](../../../use-cases/uc-004-import-clarification.md#synthetic-data-to-prepare). The text, references, layouts and prices were invented for the exercise. They are not official forms, real shipments or evidence of extraction accuracy.

The order reference is `K4`, avoiding characters that are easily confused with digits, so that only E needs a correction. In a live check on 24 December 2026, document analysis read the earlier `O1` as `01` on every page, and the new pages as printed ([#57](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/57)).

| Case | German declaration | French invoice | What to look for |
| --- | --- | --- | --- |
| A | [D1](inputs/A-D1.png) | [F1](inputs/A-F1.png) | `Wert` does not say whether CHF 40 covers one notebook or both. |
| B | [D1](inputs/B-D1.png) | [F1](inputs/B-F1.png) | `Gesamtwert` is explicit. The invoice swaps the quantity and unit price columns. |
| C | [D1](inputs/C-D1.png), [D2](inputs/C-D2.png) | [F1](inputs/C-F1.png) | One order covers two parcels. There is no packing list linking invoice lines to parcels. |
| D | [D1](inputs/D-D1.png) | [F1](inputs/A-F1.png) | The obstruction replaces the entire amount. No number is drawn underneath. |
| E | [D1](inputs/E-D1.png) | [F1](inputs/A-F1.png) | The page says `Wert CHF 80`. Only the simulated reading says CHF 40. |
| F | [D1](inputs/A-D1.png) | [F1](inputs/F-F1.png) | The invoice uses EUR for every price, including shipping. |
| G | [D1](inputs/A-D1.png) | [F1](inputs/G-F1.png) | The printed CHF 70 total conflicts with two items at CHF 40 and zero shipping. |

## Inputs and evaluation

The [fixture tests](../../../src/backends/hub/tests/test_uc004_fixtures.py) consume these files. The [shared image](../../../infra/README.md#combined-host-image) packages only `inputs/` for the [protected API](../../../src/backends/hub/src/postal_hub/uc004/api.py). The directory is not a static asset. The [adapter](../../../src/backends/hub/src/postal_hub/uc004/documents.py) resolves page IDs within the selected case using [manifest.json](inputs/manifest.json). Several cases deliberately share the exact same image. Only the original PNG bytes go to document analysis, never the manifest, generator or test answers.

The manifest's `transcripts` are hand-written text alternatives to the original images for the [accessible page viewer](../../../src/frontends/hub/src/pages/uc004/Documents.tsx). Keep each page in its printed language and column order. D's obscured amount is unreadable; E's original says CHF 80 regardless of the simulation. Update the text when editing a page. The fixture tests compare it with the printed spans. Neither extraction nor comparison nor drafting uses the transcripts.

E's `replay` is a **simulation**, not a recorded service response. Label it in the selected language. Apply it to a copy after extraction on both analysis and review, including after cache eviction. Keep the printed page and original extraction unchanged. After correction, replay a delayed copy of the old draft with its old revision, not a new drafting call. It must not restore the draft or prior approval.

These files outside `inputs/` are for tests only. Never package them or pass them to a live service:

- [expected-fields.csv](expected-fields.csv) records printed text and its rectangle on each 1200 × 800 PNG. Coordinates are pixels from the top left, with right and bottom exclusive. D's empty `value` marks the obstructed region, not zero. A source such as `F1.unitPrice` resolves via the case's F1 filename and the `unitPrice` row.
- [expected-outcomes.json](expected-outcomes.json) is hand-written independently of the renderer. Outcomes and drafting call counts refer to correctly reviewed fields, **after** correction in E. A and B include the baseline comparison. Monetary calculations use integer minor units.
- [analysis-lines.csv](analysis-lines.csv) contains hand-written readings, approximate pixel boxes and zero-based table positions for the [offline Document Intelligence double](../../../src/backends/hub/tests/uc004_analysis.py). `AB` shares a line between original images A and B. The double builds fresh SDK objects, splitting each line into words and computing Unicode spans and approximate polygons. It reads no reference answers and requires no credentials. C–G extend the exercise with invented variants, not measurements; D has no value line and E is read before its simulated error.

For A/B the double reproduces [observed differences in structure](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/10#issuecomment-7992473137), not saved responses. Only A's declaration has a detected table. Both invoices have typed CHF totals. A's first item has `Amount` but no `UnitPrice`; B's price is visible under a reordered header without a usable named field. F reproduces the structure observed in [#53](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/53): the merchandise item is followed by the `Port` row listed as a described item with its EUR amount. Empty item objects stand in for uninspected or unhelpful fields. The incorrect order readings `X7` and `Z4`, their agreement or disagreement, table contents and confidence scores are invented. There is no observed drafting response.

## Reproduce

From the repository root with Python 3.12, uv and Node.js 24, install the [frontend dependencies](../../../src/frontends/README.md#shared-hub-toolchain) once for the locked Selawik fonts. The renderer uses its own [Pillow lock](generate.py.lock), not an application dependency. No browser, Azure account or model is needed.

```sh
npm --prefix src/frontends/hub ci --ignore-scripts --no-audit --no-fund
uv run --locked --script data/synthetic/uc-004/generate.py --check
uv run --locked --project src/backends/hub pytest -q src/backends/hub/tests/test_uc004_fixtures.py
```

To regenerate, run `uv run --locked --script data/synthetic/uc-004/generate.py` without `--check`. This redraws the PNGs and measures the spans in `expected-fields.csv`. It does not rewrite the manifest, expected outcomes or simulated readings. Review the changed pages side by side and check the field locations against the printed values before committing.
