# UC-002: Sorting line anomaly investigation

**Status:** Draft

**Perspectives:** Operations

**Priority:** 5/10. Automation makes investigation plausible, but no public failure rate or unmet monitoring need is established.

## At a glance

A maintenance engineer checks whether a temperature spike has support from other measurements. A comparison with a reference run highlights evidence for and against a possible explanation, not a diagnosis.

| | |
| --- | --- |
| **Input** | Two five-minute measurement series and two maintenance notes. |
| **AI step** | Compare patterns and explain which signals support or weaken a hypothesis. |
| **Output** | Aligned plots, differences, evidence links and unanswered questions. |
| **Person decides** | The maintenance engineer selects the next inspection, never an automatic restart. |
| **What we build** | A replay console with a selectable time window and a reviewable finding. |

### Auf einen Blick (Deutsch)

Eine Fachperson der Instandhaltung prüft, ob weitere Messwerte eine Temperaturspitze bestätigen. Der Vergleich mit einem Referenzlauf zeigt, was für oder gegen eine mögliche Erklärung spricht. Er liefert keine Diagnose.

| | |
| --- | --- |
| **Eingabe** | Zwei Messreihen von je fünf Minuten und zwei Wartungsnotizen. |
| **KI-Schritt** | Muster vergleichen und erklären, welche Signale eine Vermutung stützen oder abschwächen. |
| **Ergebnis** | Zeitlich ausgerichtete Kurven, Differenzen, Belege und offene Fragen. |
| **Entscheidung durch Menschen** | Die Instandhaltung wählt die nächste Prüfung. Kein automatischer Neustart. |
| **Was wir bauen** | Eine Ansicht zum Abspielen der Messreihen mit wählbarem Zeitfenster und prüfbarem Befund. |

## Key terms

See the [postal primer](../docs/domain-primer.md). Local terms are German / French / Italian.

| Term | Meaning |
| --- | --- |
| Sorter (Sortieranlage / installation de tri / impianto di smistamento) | Machine directing parcels to the appropriate exit. |
| Reference run (Referenzlauf / cycle de référence / ciclo di riferimento) | Comparison period with matching equipment, load and parcel mix. |
| Throughput (Durchsatz / débit / portata) | Parcels processed per minute. |
| Probe (Messfühler / sonde / sonda) | Temperature sensor; its reading may differ from the actual equipment state. |
| °C, kW | Degrees Celsius for temperature and kilowatts for electrical power. |
| Artificial intelligence (AI, KI) | Here, a model explaining measured differences and uncertainty. |

## Actors and data

### Actors

| Actor | Organisation | Role in this process | In the demo |
| --- | --- | --- | --- |
| Line operator | Parcel centre | Reports a deviation. | Supplies replay and context. |
| Maintenance engineer | Technical team | Checks measurements and decides what to inspect. | Selects interval and reviews finding. |

### Documents and data

| Item | Format | From, to | Content |
| --- | --- | --- | --- |
| Recorded runs | Two five-row tables | Line recorder via operator to engineer | Minute, line, batch class, throughput, probe, power. |
| Maintenance notes | Two dated sentences in German and French | Technical team to engineer | Prior work on two lines and outstanding checks, not cause labels. |

## Workflow and value

- **Audience and setting:** Maintenance engineers investigating a Swiss parcel centre's sorting equipment.
- **Current workflow and problem:** Automated sorting is documented. The assumed manual comparison, sensor availability and time lost matching records need validation.
- **Expected benefit:** Compare with a simple threshold display on correctly identified evidence gaps and unsupported causes per replay.

## Process flow

### Today, without AI

```mermaid
sequenceDiagram
    participant O as Operator
    participant E as Engineer
    O->>E: Person flags unusual reading
    E->>E: Person aligns runs and reads notes
    E->>O: Person requests checks
```

1. The operator flags a reading; the engineer compares records.
2. **Friction:** An isolated spike can look like equipment trouble if another channel is missing (assumption).

### With the demo

```mermaid
sequenceDiagram
    participant O as Operator
    participant D as Replay console
    participant E as Engineer
    O->>D: Person supplies recorded traces
    E->>D: Person selects minutes
    D->>D: Rule aligns samples and computes differences
    D->>E: AI explains supporting and missing evidence
    E->>E: Person reviews inspection note
```

## Inputs, processing, and outputs

### Input

Five samples per run at one-minute intervals, same fictional line L1 and batch class A. German note N1: “L1: Messfühler ersetzt, Vergleichsmessung offen.” French note N2: “L2 : contrôle de la sonde terminé.” The completed probe check refers to a different line. Extract at minute 3:

| Run | Parcels/minute | Probe °C | Power kW |
| --- | ---: | ---: | ---: |
| Reference | 80 | 40 | 4 |
| Observed | 80 | 52 | 6 |

### Processing

1. **Person:** Select minutes 2–4. **Rule:** Match line, batch class, minute and throughput. Mark unmatched or missing samples; never replace them with zero.
2. **Rule:** Compute observed minus reference per matched pair. Return row identifiers and note revision. Missing power at the selected spike prevents a corroboration claim.
3. **AI:** Reconcile the multilingual notes with the selected equipment. Explain why N2 does not close L1's pending check. Use the measured differences to explain coincident versus isolated changes and competing interpretations. No invented numerical thresholds or failure probabilities.
4. **Person:** Inspect the linked interval and accept, edit or reject a proposed inspection note. Changing the interval clears the old finding.

Candidates to verify: Microsoft Foundry with bounded calculation tools; Azure Machine Learning only if enough fictional runs support comparison against a simple baseline.

### Output

| Minute | Measured difference | Draft finding |
| --- | --- | --- |
| 3 | +12 °C, +2 kW | Both rose at the same throughput. Check the equipment and the replacement probe; cause unresolved. |

Each difference opens the paired plot points. The probe replacement links to N1, not to a generated diagnosis.

## Worked example

In A, all other minutes match. The engineer opens minute 3 and N1, rejects a single-cause interpretation and requests independent checks in the local draft. In B, power remains at 4 kW: the rise is isolated, not proof of sensor failure. In C, power is missing: the result says “cannot compare” and requests more evidence.

## Demo scope

**Scenario:** 1. Compare A with the reference. 2. Replay B at the same scale. 3. Remove power in C. 4. Select a clean interval and inspect the cleared finding.

**AI contribution:** Explain differences and evidence gaps, not predict remaining life.

**Human oversight and limitations:** The maintenance engineer reviews the note. No control interface, safety verdict, work order, diagnosis or equipment release.

**Demo acceptance criteria:**

- A shows both exact differences, B shows zero power difference and C shows missing power, not zero. A clean interval shows no deviation.
- Every finding links to samples or the exact note. The pending L1 check links to N1; N2 is excluded because it concerns L2. Changing the interval removes stale claims; the engineer can reject the draft.
- Operations and the synthetic notice stay visible. AI text requires maintenance engineer review and follows the selected language without changing units.

## Synthetic data to prepare

| Case | Purpose | Key content |
| --- | --- | --- |
| A | Correlated change | Two five-minute runs, spike at minute 3 only, N1 and a similar note N2 for a different line. |
| B | Isolated signal | Same temperature, unchanged power. |
| C | Abstain | Same spike with power omitted at minute 3. |

## Implementation links

- [Workshop 01, idea 7](../workshops/2026-12-22-swiss-postal-ai/opportunities.md#7-sorter-investigation) · [Workshop 02, idea 03](../workshops/2026-12-22-postal-envisioning/README.md).

### Process and rules

- Swiss Post: [Härkingen sorting plant](https://site.post.ch/en/about-us/media-unit/press-releases/staff-at-harkingen-letter-center-now-also-sort-parcels). Describes automated parcel sorting, not these sensors or failure rates.

### Challenge and evidence

- [Systematic review of industrial machinery anomaly prediction](https://pmc.ncbi.nlm.nih.gov/articles/PMC13061873/). Industrial research motivates comparing signals, not a validated postal model.

## Critique

Existing equipment dashboards may already explain changes. Five samples illustrate reasoning, not training data or proof of predictive accuracy. Unlike [UC-001](uc-001-incident-coordination.md), a finding does not confirm an outage.

## Open questions

- Which measurements are independent? What makes two loads comparable? What evidence would justify further investigation rather than a sensor check alone?
