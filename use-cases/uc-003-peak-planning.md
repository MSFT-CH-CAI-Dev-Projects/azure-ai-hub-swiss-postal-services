# UC-003: Peak-day parcel forecasting and capacity recovery

**Status:** Draft

**Perspectives:** Operations

**Priority:** 8/10. Seasonal peaks and planning needs are documented; the opportunity to improve an existing forecast before a departure still needs testing.

## At a glance

A parcel planner sees how a late inbound scan changes the risk of leaving parcels behind at the next departure. The demo compares waiting, extending processing and moving part of the queue. The planner checks which response is still possible.

| | |
| --- | --- |
| **Input** | Earlier peak days, a queue count, inbound scans and two centres' capacity limits. |
| **AI step** | Estimate a range of additional arrivals before departure, then update it after a scan. |
| **Output** | Possible remaining parcels per option, with limiting factors and evidence. |
| **Person decides** | The parcel planner reviews the trade-offs. No transport or shift is booked. |
| **What we build** | A replay that compares a forecast with a simple baseline under the same constraints. |

### Auf einen Blick (Deutsch)

Die Disposition sieht, wie ein verspäteter Eingangsscan das Risiko verändert, dass Pakete die nächste Abfahrt verpassen. Die Demo vergleicht Abwarten, längere Verarbeitung und die Verlagerung eines Teils der wartenden Pakete. Die Disposition prüft, welche Variante noch möglich ist.

| | |
| --- | --- |
| **Eingabe** | Frühere Spitzentage, wartende Pakete, Eingangsscans und Kapazitätsgrenzen zweier Zentren. |
| **KI-Schritt** | Eine Bandbreite für weitere Eingänge bis zur Abfahrt schätzen und nach einem Scan aktualisieren. |
| **Ergebnis** | Mögliche Rückstände je Variante mit Einschränkungen und Belegen. |
| **Entscheidung durch Menschen** | Die Disposition wägt die Varianten ab. Die Demo bucht keine Transporte oder Schichten. |
| **Was wir bauen** | Eine Wiedergabe, die Prognose und einfachen Vergleichswert unter denselben Bedingungen gegenüberstellt. |

## Key terms

See the [postal primer](../docs/domain-primer.md). Local terms are German / French / Italian.

| Term | Meaning |
| --- | --- |
| Peak day (Spitzentag / jour de pointe / giorno di punta) | Day of unusually high parcel volume. |
| Inbound scan (Eingangsscan / scan d’entrée / scansione in entrata) | Here, a dated upstream event for a load not yet in the queue. |
| Residual (Rückstand / arriéré / arretrato) | Parcels remaining unprocessed by departure, not necessarily late deliveries. |
| Cut-off (Annahmeschluss / heure limite / termine di accettazione) | Last time the other centre can receive the transfer. |
| Forecast interval (Prognoseintervall / intervalle de prévision / intervallo di previsione) | Estimated low and high arrival counts, not guaranteed bounds. |
| Parcel planner (Disposition / planification / pianificazione) | Person comparing available capacity and incoming loads. |
| Wartend, Restkapazität, Zusatzfenster | Waiting parcels, remaining processing slots and additional approved processing before departure. |
| Verlagerung, Ziel frei | Transfer of waiting parcels and available space at the destination. |
| Vorzentrum, angekündigt | Upstream centre and announced load size, not a confirmed local arrival. |
| Artificial intelligence (AI, KI) | Here, a statistical learning model for future arrivals. |

## Actors and data

### Actors

| Actor | Organisation | Role in this process | In the demo |
| --- | --- | --- | --- |
| Inbound desk | Origin network | Reports loads in transit. | Supplies timed scans. |
| Capacity desk | Two centres | Confirms remaining processing, transport and receiving limits. | Revises available slots. |
| Parcel planner | Carrier | Compares options before departure. | Runs replay and reviews a scenario. |

### Documents and data

| Item | Format | From, to | Content |
| --- | --- | --- | --- |
| Arrival history | Daily table | Inbound desk to planner | Calendar, earlier scan counts and final arrivals per horizon. |
| Event log | Timestamped rows | Inbound desk to planner | Load reference, scan time and time it became known. |
| Capacity sheet | Versioned table | Capacity desk to planner | Waiting count, remaining slots, approved additional slots and transfer limits. |

## Workflow and value

- **Audience and setting:** Parcel planners at a Swiss centre before an evening departure.
- **Current workflow and problem:** Data already informs planning. The specific desks, delays, permitted actions and calculation below are demo assumptions.
- **Expected benefit:** Test whether an update changes a feasible choice. Compare arrival error, interval coverage, residual and transfers on separate fictional days, not projected savings.

## Process flow

### Today, without AI

```mermaid
sequenceDiagram
    participant I as Inbound desk
    participant P as Parcel planner
    participant C as Capacity desk
    I->>P: Person reports expected arrivals
    C->>P: Person confirms slots
    P->>P: Rule compares weekday average with capacity
    P->>C: Person asks what can still change
```

1. In the illustrative baseline the planner estimates remaining arrivals from comparable weekdays.
2. **Friction:** A delayed scan may invalidate the comparison while there is still time to act (assumption).

### With the demo

```mermaid
sequenceDiagram
    participant I as Inbound desk
    participant D as Replay
    participant C as Capacity desk
    participant P as Parcel planner
    I->>D: Rule admits events known so far
    D->>D: AI updates arrival interval
    C->>D: Person revises capacity
    D->>P: Rule shows feasible options and residuals
    P->>D: Person reviews comparison
```

## Inputs, processing, and outputs

### Input

Illustrative German tables: 12 prior weeks of daily snapshots including earlier peaks, two replay days held out, one upstream load and two capacity revisions. Counts are parcels; the departure is at 18:00. No local processing occurs during these replay minutes.

```text
16:00 K1 Wartend 900, Restkapazität 1’200, Zusatzfenster 150 bestätigt.
16:00 K1 Verlagerung 200, Fahrzeug 200, Ziel frei 200, Abfahrt 16:20, Fahrt 25 Minuten, Annahme bis 17:00.
16:05 S1 Eingang am Vorzentrum 15:55, Ladung L7, 300 angekündigt.
16:10 K2 Ziel frei 0, sonst unverändert.
```

### Processing

1. **Rule:** Freeze each view at the time information arrived. Keep final counts hidden until replay ends. Compare the same-weekday mean with a scan-aware rule: replace the historical contribution of each newly scanned load with its announced size, once per load reference. For L7 replace 100 of the 300 expected parcels with 300. S1 never adds to the local queue.
2. **AI:** Train on earlier fictional days only. Replay saved predictions computed offline for each snapshot from history, calendar and scans available at that time. Show the median and the 10th and 90th percentiles alongside both baselines. Retain model version, input rows and forecast time.
3. **Rule:** Compare mutually exclusive alternatives. Wait adds nothing. An approved extension adds 150 local slots before departure. Transfer removes 200 waiting parcels only if available now, transport and receiving slots suffice, departure is still ahead and arrival meets the cut-off. The receiving centre must be able to process these parcels before its own departure.
4. **Rule:** For each arrival estimate, calculate `max(0, waiting − transferred + arrivals − remaining slots − additional slots)`. Apply identical constraints to the baseline. A missing limit blocks that option; a missing local count blocks the calculation.
5. **Person:** Review, annotate or reject a scenario. A changed limit clears the previous selection and recalculates alternatives.

Candidates to verify against current documentation: Azure Machine Learning for quantile forecasting and Azure Container Apps for replay and deterministic checks.

### Output

Illustrative forecast snapshots for checking arithmetic, not required predictions of a newly trained model. The first two estimates are arrival baselines. The last three columns are residual ranges for the illustrated model interval.

| Known at | Weekday | Scan-aware | Model median (interval) | Wait | Extend | Transfer |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 16:00 | 300 | 300 | 400 (200–600) | 0–300 | 0–150 | 0–100 |
| 16:05 | 300 | 500 | 500 (400–600) | 100–300 | 0–150 | 0–100 |
| 16:10 | 300 | 500 | 500 (400–600) | 100–300 | 0–150 | Blocked by K2 |

Open a cell to see the forecast snapshot, history window, scan references, capacity revision and calculation. A zero lower bound does not guarantee clearing the queue.

## Worked example

In A, the weekday estimate is 300, suggesting no residual if the planner waits. S1 raises the illustrative lower estimate to 400. At 16:05 a transfer arriving at 16:45 fits. The planner inspects extension instead: with 400 arrivals it clears the queue, but with 600 it leaves 150. Reveal 500 actual arrivals: waiting would leave 200 and extension 50. The scan-aware rule ties the illustrative model median. In B, K1 lacks the queue count. Show the forecast separately and ask for a count instead of ranking plans.

## Demo scope

**Scenario:** 1. Compare A with both baselines. 2. Reveal S1 and inspect the low and high outcomes for extension. 3. Reveal actual arrivals and compare errors. 4. Replay B. Use K2 separately to check the shared transfer rule.

**AI contribution:** Estimate demand and uncertainty, not authorise extra capacity.

**Human oversight and limitations:** The parcel planner reviews the options. No booking, dispatch, staff assignment or assertion of delivery delay.

**Demo acceptance criteria:**

- With the illustrative inputs the calculation reproduces the table. S1 is absent before 16:05; replaying it twice leaves the scan-aware estimate at 500. K2 withdraws transfer. Actual arrivals stay hidden until revealed.
- In the model replay, the saved predictions open their model version and input window. Compare each point estimate's absolute error against the same outcome, even if a baseline wins.
- Each estimate and constraint opens its source. B shows unknown residuals, not a zero queue.
- Every screen shows Operations, synthetic data and the need for parcel planner review. Explanations follow the selected language without changing counts or the open replay.

## Synthetic data to prepare

| Case | Purpose | Key content |
| --- | --- | --- |
| A | Peak and revision | Earlier peaks and ordinary days, matching weekdays averaging 300 including 100 from L7's route, S1, K1, K2, illustrative calculation inputs, saved model predictions and withheld outcome 500. |
| B | Missing count | Second day with blank waiting count and independent history cut-off. |

## Implementation links

- [Workshop 01, idea 1](../workshops/2026-12-22-swiss-postal-ai/opportunities.md#1-peak-day-recovery) · [Workshop 02, idea 05](../workshops/2026-12-22-postal-envisioning/README.md).

### Process and rules

- Swiss Post: [planning with data](https://digital-commerce.post.ch/de/pages/blog/2022/mengenprognose-mit-daten). A 2022 account of forecasting for delivery and staffing, not today's centre workflow.

### Challenge and evidence

- Swiss Post: [2025 Christmas volumes](https://site.post.ch/de/ueber-uns/aktuell/mehr-pakete-zu-weihnachten-als-letztes-jahr-post-dankt-postlerinnen-und-postlern-fur-riesigen-einsatz). National peak, not a site backlog.
- [Short-horizon parcel forecasts](https://arxiv.org/html/2602.03135v1). Preprint using simulated data and three test days, not Swiss validation.

## Critique

A scan-aware estimate with the same rules may suffice. Two replay days illustrate behaviour, not calibration. Share transfer checks with [UC-001](uc-001-incident-coordination.md), but test forecast uncertainty rather than incident notices. No stoppage is assumed.

## Open questions

- Which scans arrive early enough to matter? Which options are actually available? What interval coverage and trade-off between residuals and transfers would planners accept?
