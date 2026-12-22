# Workshop 01 | Where could AI help Swiss postal services?

**English** · [Deutsch](README.de.md) · [All workshops](../README.md)

**Follow-up:** [Workshop 02](../2026-12-22-postal-envisioning/README.md) maps all ten ideas. Selected: 1 → [UC-003](../../use-cases/uc-003-peak-planning.md), 2 → [UC-004](../../use-cases/uc-004-import-clarification.md), 3 + 9 → [UC-005](../../use-cases/uc-005-delivery-dispute.md), 7 → [UC-002](../../use-cases/uc-002-sorter-investigation.md). Ideas 1 and 5 also informed [UC-001](../../use-cases/uc-001-incident-coordination.md); the label outage remains distinct.

**22 December 2026 · Desk research, not customer interviews.** These are hypotheses for a discussion with operations, product, engineering and data science teams. They are not an agreed roadmap, statements about internal systems or claims of savings. The public examples below do not imply endorsement.

**Start with import clarification.** Incomplete declarations can stop clearance. Can a specialist see which fields disagree across languages without asking for information twice? Then switch to **peak-day recovery**. Swiss Post handled 1.3 million parcels on 2 December 2025 and has described using volume forecasts. What could a planner still change if a late arrival threatens the last departure? Compare doing nothing with two alternatives, then change one assumption live.

**Kurzfassung.** Die Briefmenge sinkt, während das Paketgeschäft wächst und die Margen knapp bleiben. Die Zustellqualität ist hoch. Wir schlagen deshalb vor, zuerst zwei Fragen zu prüfen: Welche Handlungsmöglichkeiten bleiben bei einer unerwarteten Paketspitze? Und wie lassen sich widersprüchliche Angaben bei der Importverzollung früh erkennen? Die Fachperson entscheidet. Die Prioritäten beruhen auf öffentlichen Quellen, nicht auf einem bestätigten Bedarf.

## What the evidence changes

- **Protect service while volumes shift.** In H1 2026, Swiss Post reported 5.6% more parcels, 5% fewer letters and 11% fewer counter inpayments. Growth has not made up for the decline. Across the Swiss market, cross-border imports are particularly important. [Economics and market evidence](evidence.md#economics-and-service)
- **Don't claim delivery is broken.** In 2025 both measured domestic universal-service parcel categories beat their targets. Reports to the regulator illustrate exceptions, not their frequency. Ask about the work per difficult case. [Service quality](evidence.md#economics-and-service)
- **Assume capable incumbents.** The operator has described forecasting, customs automation, sorting robots and a voicebot. Test a specific improvement over a credible alternative, including a simple rule or form. [Existing capabilities](evidence.md#operations-and-existing-tools)

## Ranked questions for discovery

Read the [opportunity notes](opportunities.md) for the workflow, Azure options, counterargument and test for each row. The [source register](evidence.md) separates operator claims, independent evidence and technical feasibility. The [reuse assessment](reuse.md) compares patterns, not customer implementations.

| Idea | Question and primary reviewer | Discovery score /10 | E + I + R + G | Evidence |
| --- | --- | ---: | --- | --- |
| 2 | [Which import document needs clarification?](opportunities.md#2-import-clarification) · clearance specialist | 8 | 3 + 2 + 2 + 1 | M1, P4, P5, P11 |
| 1 | [How can we recover before a peak-day cut-off?](opportunities.md#1-peak-day-recovery) · parcel planner | 8 | 2 + 3 + 2 + 1 | P1, P2, P3, T1 |
| 4 | [Where could a changing network reduce access?](opportunities.md#4-network-access) · network planner | 7 | 2 + 3 + 2 + 0 | M1–M4 |
| 3 | [What if tracking and the recipient disagree?](opportunities.md#3-missing-parcel-enquiry) · service agent | 6 | 2 + 2 + 1 + 1 | M1, P6 |
| 5 | [What can still ship during a label outage?](opportunities.md#5-shipping-service-interruption) · incident lead | 6 | 2 + 2 + 1 + 1 | P7 |
| 8 | [Is a damage report reviewable?](opportunities.md#8-damage-evidence) · claims specialist | 5 | 2 + 1 + 1 + 1 | P6, T2 |
| 6 | [Which van orders risk missing the peak?](opportunities.md#6-fleet-supply-risk) · fleet planner | 5 | 2 + 2 + 1 + 0 | P8 |
| 7 | [What changed on the sorting line?](opportunities.md#7-sorter-investigation) · maintenance engineer | 5 | 1 + 2 + 1 + 1 | P1, P3 |
| 9 | [Can a caller hand over without repeating details?](opportunities.md#9-voice-handoff) · contact-centre agent | 4 | 1 + 2 + 1 + 0 | P6, P9 |
| 10 | [Can a partner practise difficult exceptions?](opportunities.md#10-partner-practice) · trainer | 3 | 1 + 1 + 1 + 0 | M1, P7, P10 |

**How to challenge the order.** Sum four editorial judgements, not implementation effort or stage appeal:

- **E — evidence (0–3):** none, adjacent capability, documented workflow/change, or a documented blocker at the proposed decision. A rule alone or supplier delays without a reported shortage do not earn 3.
- **I — consequence (0–3):** none, local rework, delayed service/capacity, or network-wide service trade-off if mishandled.
- **R — reach (0–2):** unknown population, bounded segment, or quantified broad exposure of the underlying process. Exposure is **not** an exception rate.
- **G — remaining gap (0–2):** no distinct unmet step established, plausible incremental decision, or confirmed unmet need from practitioners. Nothing here earns 2.

Rows are ordered by score, then evidence and remaining gap. Otherwise the ideas are tied. Numbers identify ideas, not rank or catalog priority. Differences of one point are fragile. If an incumbent already handles the **specific decision**, drop the idea regardless of score. No budget, operational data or site access is assumed.

## What changed after the rubber-duck review

| Ideas | Recommendation after challenge |
| --- | --- |
| 2, 1 | **Interview first.** Peak-day evidence fell from 3 to 2: the surge is measured, not the alleged missed departure. Imports win the tie on documented blockage. Check Passar coverage and whether a better form would suffice. For planning, separate the value of prediction from the value of the solver. |
| 4 | **Do not lead with this.** Broad exposure earns 2 for reach, but no gap beyond existing mapping tools is established. Network changes were already announced. Discuss service access only if invited, not site closures. |
| 3, 8, 9 | **Third conversation if needed:** focus on disputed delivery, not a tracking bot. Voice can be an input. Damage is a separate process that might share an evidence viewer, not the same eligibility rules. |
| 5, 10 | **Share one interruption scenario.** A decision table might beat AI. No independent training need has been demonstrated. |
| 6, 7 | **Require stronger evidence.** No reported fleet shortfall or sorter failure rate. Do not promote solely because a telemetry demo looks convincing. |

Synthetic replays can expose incorrect calculations, unsupported claims and unsafe suggestions. They cannot establish live forecasting accuracy, savings or demand. Seek practitioner feedback and publicly shareable aggregate benchmarks, never operational records.

## Next conversation, not implementation

1. Ask a planner and an import specialist to describe the last *type* of exception, without sharing a real case. What can still change, by when and with whose approval?
2. Ask which existing tool, service target and baseline to compare against. Would a better form or dashboard solve it? Which false alarm would cost most?
3. Re-score or discard each idea. Choose the workflows first, then agree perspectives and reviewing roles. Only subsequently promote selected ideas into the [catalog](../../use-cases/README.md).
