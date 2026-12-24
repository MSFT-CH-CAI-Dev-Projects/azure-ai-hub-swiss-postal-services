# UC-004: Import declaration clarification

**Status:** Implemented

**Perspectives:** Service

**Priority:** 8/10. Missing or inconsistent value information can block import processing; the frequency of exceptions not caught by existing automation is unknown.

## At a glance

A clearance specialist checks whether a declared amount covers one item or the whole parcel. The demo highlights conflicting fields on two documents and drafts a question only when the evidence supports it.

| | |
| --- | --- |
| **Input** | A parcel declaration, invoice and optional evidence linking items to parcels. |
| **AI step** | Read differently labelled fields across languages and draft a clarification. |
| **Output** | Linked document highlights, a checked calculation and a question or reason to stop. |
| **Person decides** | The clearance specialist decides whether to ask for evidence. The demo never sets customs value or releases goods. |
| **What we build** | A side-by-side document review with editable extracted fields and a draft question. |

### Auf einen Blick (Deutsch)

Eine Fachperson für die Importverzollung prüft, ob der deklarierte Betrag für einen Artikel oder für das ganze Paket gilt. Die Demo markiert widersprüchliche Felder in zwei Dokumenten und formuliert nur bei ausreichenden Belegen eine Rückfrage.

| | |
| --- | --- |
| **Eingabe** | Zolldeklaration, Rechnung und gegebenenfalls ein Beleg zur Zuordnung der Artikel zu den Paketen. |
| **KI-Schritt** | Unterschiedlich bezeichnete Felder in mehreren Sprachen auslesen und eine Rückfrage entwerfen. |
| **Ergebnis** | Verknüpfte Markierungen, eine geprüfte Berechnung und eine Frage oder ein Grund zum Anhalten. |
| **Entscheidung durch Menschen** | Die Fachperson entscheidet, ob sie Belege anfordert. Die Demo legt keinen Zollwert fest und gibt keine Waren frei. |
| **Was wir bauen** | Eine Vergleichsansicht mit korrigierbaren Feldern und dem Entwurf einer Rückfrage. |

## Key terms

See the [postal primer](../docs/domain-primer.md). Local terms are German / French / Italian.

| Term | Meaning |
| --- | --- |
| Import clearance (Importverzollung / dédouanement à l’importation / sdoganamento all’importazione) | Customs processing for goods entering the country. |
| Declaration (Zolldeklaration / déclaration en douane / dichiarazione doganale) | Sender's description of goods, quantities and values; CN22 and CN23 are postal declaration forms. |
| Commercial invoice (Handelsrechnung / facture commerciale / fattura commerciale) | Seller's record of items, prices, currency and charges for an order. |
| Packing list (Packliste / liste de colisage / distinta di imballaggio) | Evidence of which items went into which parcel. |
| Value clarification (Wertabklärung / clarification de la valeur / chiarimento del valore) | Request for missing or unclear value evidence, not a valuation. |
| Customs value (Zollwert / valeur en douane / valore in dogana) | Value used for customs purposes, not inferred from a single price. |
| CHF | Swiss francs. |
| EUR | Euros. A currency mismatch blocks the demo comparison. |
| Wert, Hefte, cahiers | The invented declaration says “value” without a unit or total label. Both item descriptions mean notebooks. |
| Prix unitaire, port, Versand | Unit price and shipping charges; “port” and “Versand” both refer to shipping. |
| Artificial intelligence (AI, KI) | Here, document field extraction and drafting. |

## Actors and data

### Actors

| Actor | Organisation | Role in this process | In the demo |
| --- | --- | --- | --- |
| Seller and sender | Merchant | Supplies declaration and invoice. | Fictional document author. |
| Recipient | Buyer | Can supply order or payment evidence. | Simulated evidence only. |
| Clearance specialist | Carrier | Checks whether the information is adequate. | The presenter plays this role, checking fields against the original pages and reviewing the wording. |
| Customs authority | Public administration | Handles customs decisions. | Outside the review, no submission. |

### Documents and data

| Item | Format | From, to | Content |
| --- | --- | --- | --- |
| Declaration | One invented page per parcel | Sender to specialist | Parcel reference, description, quantity, amount and currency. |
| Invoice | One page for the order | Seller via recipient to specialist | Item lines, unit prices, total and shipping. |
| Packing list | Optional table | Sender via recipient to specialist | Parcel, invoice line and allocated quantity. |

```mermaid
erDiagram
    ORDER ||--|| INVOICE : covers
    ORDER ||--|{ PARCEL : contains
    PARCEL ||--|| DECLARATION : has
    PARCEL ||--o{ ALLOCATION : lists
    INVOICE ||--|{ LINE : itemises
    LINE ||--o{ ALLOCATION : supplies
```

These are demo relationships, not an official data standard. Without allocations, an order total may not be comparable to one parcel.

## Workflow and value

- **Audience and setting:** A carrier's clearance specialist handling an import exception in Switzerland.
- **Current workflow and problem:** Inadequate declarations can lead to requests for supporting documents. Manual side-by-side reconciliation and repeat contacts are assumptions to validate.
- **Expected benefit:** Compare with a required-fields form and arithmetic checks. Count missed conflicts, unnecessary questions and unsupported values by language and image quality.

## Process flow

### Today, without AI

```mermaid
sequenceDiagram
    participant S as Sender
    participant C as Clearance specialist
    participant R as Recipient
    participant A as Customs authority
    S->>C: Person supplies declaration
    C->>R: Person requests missing evidence
    R->>C: Person supplies invoice
    C->>C: Person reconciles amounts
    C-->>A: Person continues separately if ready
```

1. The specialist checks whether the declaration is sufficient.
2. **Friction:** Insufficient information can block processing (operator guidance). Confusing unit and total prices is an illustrative cause, not a reported rate.

### With the demo

```mermaid
sequenceDiagram
    participant S as Sender
    participant R as Recipient
    participant D as Document review
    participant C as Clearance specialist
    S->>D: Person supplies fictional declaration
    R->>D: Person supplies fictional invoice
    D->>C: AI extracts fields with page locations
    C->>D: Person verifies or corrects fields
    D->>D: Rule checks scope and arithmetic
    D->>C: AI drafts only for a supported discrepancy
    C->>C: Person decides next step
```

## Inputs, processing, and outputs

### Input

Two fictional page images, German declaration D1 and French invoice F1. Order K4 contains a single parcel P1. The vague value label is deliberate, not a claim about how CN22 or CN23 defines a field. No actual labels, personal codes, addresses or official form images.

```text
D1  P1 | K4 | 2 Hefte | Wert CHF 40 | Versand CHF 0
F1  P1 | K4 | 2 cahiers | prix unitaire CHF 40 | port CHF 0 | total CHF 80
```

### Processing

1. **AI:** Extract each value, label and page region without silently interpreting “Wert” as a unit price. **Person:** Check the highlights and correct misread fields.
2. **Rule:** Require readable, reviewed fields for the same order, parcel, items and quantities. Require CHF and explicitly zero shipping on both pages. A split order without allocations, missing fields or incompatible evidence stops the comparison for manual review. Do not convert currencies or assume a missing charge is zero.
3. **Rule:** Check that the invoice total equals quantity times unit price. An inconsistent invoice stops the comparison. An explicit matching total needs no question. Only offer a unit-versus-total question if the declaration label is ambiguous, quantity exceeds one and its amount matches the unit price but not the verified invoice total. Other discrepancies require manual review.
4. **AI:** For that discrepancy only, draft a neutral question in the presenter's selected language using the linked values. **Person:** Edit, accept locally or reject. Any field correction invalidates the old draft and its review. Recheck the corrected fields before generating a replacement.

Candidates checked on 22 December 2026: Document Intelligence [Layout](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/prebuilt/layout?view=doc-intel-4.0.0) provides text and page coordinates, not the meaning of “Wert”. The [printed text matrix](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/language-support/ocr?view=doc-intel-4.0.0) includes German and French. The [invoice matrix](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/language-support/prebuilt?view=doc-intel-4.0.0#invoice) lists French for France, not Switzerland. Check the CHF amount and currency against the image rather than inferring them from language. [Structured output in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/structured-outputs?view=foundry) can constrain the shape of a draft, not prove its claims. Confirm the exact model, regional availability and quota before planning a deployment.

### Output

| Evidence | Checked finding | Draft for review |
| --- | --- | --- |
| D1 value and quantity; F1 line, shipping and total | 2 × CHF 40 = CHF 80. D1 shows CHF 40 without a unit label. | “Beziehen sich die CHF 40 auf ein Heft oder auf beide Hefte zusammen?” |

Each amount opens the corresponding page region. A corrected field retains the original reading and the reviewer's change.

## Worked example

The specialist confirms P1 on both pages and checks zero shipping. The unit and total values explain two plausible readings of D1. The specialist edits the question to mention P1 but sends nothing. In B, D1 explicitly says total CHF 80: no question. In C, F1 covers two parcels and the packing list is missing. The system cannot assign CHF 80 to P1; the specialist requests the allocation in the simulated review.

## Demo scope

**Scenario:** 1. Trace A's question to both pages. 2. Replay the correction in E and compare with clean B. 3. Switch to split order C. 4. Compare the obscured amount in D with readable but incompatible evidence in F and G.

**AI contribution:** Locate fields and draft wording, never guess unreadable values or infer intent.

**Human oversight and limitations:** The clearance specialist owns follow-up. No customs valuation, tariff classification, fraud finding, duty calculation, submission, release or message delivery.

**Demo acceptance criteria:**

- A links both prices to exact fields. B produces no question. C marks allocations missing, and D marks the field unreadable without suggesting a number.
- In E, correcting the misread amount to CHF 80 removes the previous question and review status, even if an earlier draft returns late. The original page and corrected reading remain visible. The amount now agrees numerically, but the label remains ambiguous: show manual review, not B's explicit match. Rejecting or accepting never sends a request.
- F identifies the currency mismatch without conversion. G highlights the invalid invoice calculation. Neither drafts a question. Switching cases clears the previous result.
- Compare A and B with a form that checks required fields and invoice arithmetic only. Both pass those checks. The cross-document comparison flags only A. Attribute the comparison to rules, not to the language model.
- Every screen shows Service, synthetic data and the need for clearance specialist review. The question follows the selected language; original evidence and currency remain unchanged.

## Synthetic data to prepare

| Case | Purpose | Key content |
| --- | --- | --- |
| A | Ambiguous price | D1 and F1 with field locations and a single parcel. |
| B | Match | Explicit CHF 80 total, same invoice with columns reordered. |
| C | Unknown allocation | Two parcel declarations, order-level invoice, no packing list. |
| D | Poor scan | D1 with its amount obscured, F1 unchanged. |
| E | Correct a reading | Page shows “Wert CHF 80”, F1 unchanged. Replay a deliberately misread CHF 40 and stale draft, clearly labelled as simulated, then correct it against the page. |
| F | Different currencies | D1 in CHF, F1 with all prices in EUR. |
| G | Invalid invoice | D1 unchanged, F1 shows two at CHF 40, zero shipping and a printed total of CHF 70. |

## Implementation links

- [Implementation plan](../docs/implementation/uc-004-import-clarification.md) · [Parent issue #2](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/2)
- [Synthetic source pages and reference outcomes](../data/synthetic/uc-004/README.md)
- [Service review workspace](../src/frontends/hub/src/pages/uc004/ImportReview.tsx) · [Offline walkthrough and screenshots](../src/frontends/README.md#uc-004-import-review)
- [Protected evidence API](../src/backends/hub/src/postal_hub/uc004/api.py) · [Document analysis and source mapping](../src/backends/hub/src/postal_hub/uc004/evidence.py)
- [Review and comparison rules](../src/backends/hub/src/postal_hub/uc004/comparison.py) · [Constrained question drafting](../src/backends/hub/src/postal_hub/uc004/drafting.py)
- Infrastructure: [hosted AI option](../docs/deployment.md#hosted-ai-for-uc-004) through the [deployment entry point](../infra/main.bicep), with [budget](../infra/budget.bicep), [regional services](../infra/uc-004-services.bicep) and [account access](../infra/uc-004-access.bicep)
- [Workshop 01, idea 2](../workshops/2026-12-22-swiss-postal-ai/opportunities.md#2-import-clarification) · [Workshop 02, idea 04](../workshops/2026-12-22-postal-envisioning/README.md).

### Process and rules

- Swiss Post: [import questions](https://www1.post.ch/en/business-solutions/exports-imports-and-customs-clearance/imports/faqs-about-imports-customs-and-vat) and [value clarification](https://www3.post.ch/en/receiving-mail/import-customs-clearance/value-clarification). Declaration forms and supporting evidence; the demo is not a copy of the actual form.

### Challenge and evidence

- Swiss Post: [insufficient declarations](https://www3.post.ch/en/receiving-mail/import-customs-clearance). Establishes the blocker, not its frequency.
- [Workshop evidence P5 and P11](../workshops/2026-12-22-swiss-postal-ai/evidence.md#operations-and-existing-tools). Existing commercial automation and changing import procedures limit assumptions about unmet demand.

## Critique

Better sender forms or a fixed question template may suffice. Compare the linked draft with a template using the same verified fields. A correct calculation alone does not demonstrate an AI benefit. The layouts and injected error illustrate review behaviour, not extraction accuracy or a shortcoming of any operator. Unlike [UC-005](uc-005-delivery-dispute.md), this reconciles amounts and parcel scope, not a reported event.

## Open questions

No open scope questions. The first demo uses these assumptions, not claims about an operator's internal process:

- **Review workflow:** The role, review steps and exception rules illustrate a plausible workflow based on public information and the fictional pages. They have not been validated by a clearance specialist. No external participant or operational decision is needed.
- **Available evidence:** Use prepared cases only, with the declaration and invoice already supplied. No live intake or user uploads. Treat a missing allocation as a reason to stop, not evidence that a parcel is undervalued.
- **Upstream checks:** Assume a completed form can pass basic validation yet still need cross-document review. This is an exercise, not a claim about a real customs system.
- **Contact threshold:** Only case A merits a draft after correct review. The specialist decides whether to use it. All other final states either match or require manual review.
