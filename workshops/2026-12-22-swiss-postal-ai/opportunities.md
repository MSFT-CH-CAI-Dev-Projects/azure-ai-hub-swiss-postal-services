# Ten decisions worth testing

**English** · [Deutsch](opportunities.de.md)

[Ranking](README.md) · [Evidence keys](evidence.md) · [Reuse](reuse.md)

All examples are hypothetical. Use invented sites, events, documents, images and voices only. Each result should point to its inputs, expose uncertainty and let the reviewer reject it. No live lookups, messages, equipment actions or transactions. The tests below are ways to disprove an idea, not agreed acceptance criteria.

## 1. Peak-day recovery

**Need.** The operator already forecasts demand. The harder question may be which response is still feasible *after* a surprise. Seasonal surges, networks of sorting centres and modernisation make capacity a credible discussion (P1–P3). A late inbound load is a scenario, not a reported incident.

**Show.** A parcel planner sees a fictional centre with 900 items waiting, room to process 1,200 before departure and an inbound estimate of 200–600 more. That means 0–300 left over, not a certain delay. Reveal an updated scan. Compare waiting, using an extra processing window and transferring part of the load. Then remove the receiving site's spare capacity: the transfer must disappear, even if a model previously recommended it.

**AI and boundary.** Azure Machine Learning could forecast arrivals from calendar, history and event updates (T1). A separate capacity calculation or constrained solver checks travel time, cut-offs and receiving headroom. A Foundry model is optional for explanation; it does not generate the plan. The planner decides; never assign shifts or dispatch vehicles.

**Challenge.** Replay held-out synthetic peak days with only information available at each decision time. Compare against same-weekday estimates and the same solver, then against doing nothing. Track forecast error, interval coverage, missed cut-offs and extra transfers separately. If no action remains by the time the signal arrives, better prediction is irrelevant. Ask which lever is actually available.

## 2. Import clarification

**Need.** Imports are growing across the market. Incomplete declarations trigger clarification, yet automation already exists (M1, P4–P5). The opportunity is reconciling exceptions, not calculating duties.

**Show.** A fictional declaration says “two items, CHF 40”; the invoice shows two items at CHF 40 each. A clearance specialist sees both highlighted fields and a draft question asking whether the declaration covers one or both items. A second case has a matching total: no question. A split shipment without a packing list stays unresolved.

**AI and boundary.** The AI test is extracting quantities, currencies and totals with page locations across varied multilingual layouts using Azure Document Intelligence. Rules check arithmetic and currency compatibility. Compare a fixed clarification template with an optional Foundry draft in the selected language. A specialist checks the evidence and decides the next step. No inferred customs value, tariff classification, duty, fraud finding or release.

**Challenge.** Compare with a required-fields form plus arithmetic checks. Count missed conflicts, unnecessary requests and unsupported field values by language and scan quality. If the problem is absent sender data rather than document interpretation, improve intake instead. Which discrepancies cause repeat contacts? Which are already caught upstream or by the evolving Passar process (P11)? Is there even a separate invoice to reconcile?

## 3. Missing parcel enquiry

**Need.** Delivery exceptions exist, but neither national punctuality nor regulator submissions tell us how much agent time they consume (M1, P6).

**Show.** A service agent compares a tracking timeline and a recipient note. Extract the stated non-receipt and link to its sentence. Fixed checks show whether a delivery event is absent, the published delivery time has passed by more than two days and the recipient confirms non-receipt. If tracking says delivered but the person disagrees, show the conflict and escalate, not “parcel lost”. The agent reviews a draft response.

**AI and boundary.** Use Azure AI Search for applicable guidance and a Foundry model for summarisation. The event clock and rules, not generated text, determine missing prerequisites. No investigation opened or reimbursement promised.

**Challenge.** Compare with tracking plus a checklist. Measure unsupported statements, missed contradictions and time to a correct next step. If most requests are simple tracking queries, keep self-service. Ask what information staff must still reconstruct.

## 4. Network access

**Need.** Counter demand is changing while universal service remains costly. Access targets were met and a network transition was announced, so look for local effects hidden by an average, not a presumed compliance failure or a recommendation to close sites (M1–M4).

**Show.** A network planner tests shorter opening hours versus extra partner capacity in a fictional rural district. Compare forecast demand, travel time and queues by area, including households relying on physical access. Reveal a village whose travel time rises while the district average improves.

**AI and boundary.** Azure Machine Learning estimates demand by channel; deterministic travel-time and service-availability calculations show the impact. Compare plausible substitution rates, including no switch to digital. A planner reviews alternatives; no closure, entitlement or legal compliance verdict.

**Challenge.** Compare with a static catchment map and unchanged demand. Inspect worst-served zones and sensitivity to assumptions, not just cost. If outcomes depend entirely on invented channel-switching behaviour, demonstrate uncertainty rather than rank sites. Ask which services must remain reachable.

## 5. Shipping service interruption

**Need.** Fallback instructions differ by product and customer type (P7). It is unknown whether people struggle to apply them under pressure.

**Show.** A synthetic label service interruption affects two urgent business shipments. One can use a reserve barcode; the other requires electronic data submission and must wait. Change the incident status mid-draft. An incident lead sees affected orders and reviews revised multilingual guidance.

**AI and boundary.** Azure AI Search retrieves versioned procedures. Fixed service rules filter alternatives; a Foundry model drafts consistent guidance with citations. Stale or conflicting instructions block the draft. No changes to shipping systems or automatic publication.

**Challenge.** Compare guidance accuracy and update latency with a decision table and message templates. If exceptions are few and stable, use the table alone. Ask who owns the current procedure.

## 6. Fleet supply risk

**Need.** Heavy usage, special equipment and limited supply complicate procurement, but the fleet provider says it meets demand (P8).

**Show.** A fleet planner compares expected van arrivals and seasonal needs. Azure Machine Learning estimates delivery ranges from fictional order histories. Rules exclude vehicles lacking required features. A delayed batch changes the risk window; compare reserve capacity with a revised delivery schedule. A planner decides, not an automated purchasing or roadworthiness system.

**Challenge.** Compare shortage warnings and false alarms against promised dates plus a buffer. New models or sparse orders may make historical estimates useless. Ask whether earlier warning changes any sourcing option.

## 7. Sorter investigation

**Need.** Automated centres have many interacting components (P1, P3). No evidence here establishes frequent breakdowns.

**Show.** An engineer sees rising queue times on one fictional line. Azure Machine Learning compares cycle-time distributions for similar load and parcel mix. A Foundry model links anomalies to the relevant interval and maintenance notes. Reveal a change in parcel mix that explains the slowdown, or a missing sensor that prevents a conclusion. The engineer decides whether to investigate; no diagnosis, restart or release.

**Challenge.** Compare with fixed thresholds on simulated faults and normal peaks. Track detection lead time and false alarms per shift. If existing monitoring already explains the deviation, discard. Ask what telemetry exists independently of vendor alarms.

## 8. Damage evidence

**Need.** Reporting channels already exist (P6). The unverified question is whether staff receive enough usable evidence the first time.

**Show.** Azure Content Understanding could associate a fictional report with visible packaging, padding and item views. Highlight a blurred or missing view rather than infer damage from it. A claims specialist reviews a draft request. No liability, suspected misconduct or payment judgement; reference-image research (T2) does not justify those conclusions.

**Challenge.** Compare with guided photo capture alone. Count unnecessary retakes and overlooked missing views. Ask whether photo quality, rather than another dependency, drives follow-up. Keep separate from a lost item with no photos.

## 9. Voice handoff

**Need.** A voicebot is already in use (P9). Repeated explanations during transfer are a hypothesis, not a finding.

**Show.** Use Voice Live with a scripted fictional call. The caller corrects a reference mid-sentence; the assistant reads it back and presents the agent with confirmed versus unresolved details linked to the exchange. Uncertain digits stop lookup. No recording retained or real transfer. The agent decides how to proceed.

**Challenge.** Compare transcription corrections, repeated questions and wrong-reference retrieval against a keyed form in each language. Test dialects separately before promising support. If there is no distinct transfer problem, make voice an optional input to #3, not another demo.

## 10. Partner practice

**Need.** A sizeable partner network and existing training make practice plausible but do not establish a skills gap (M1, P10).

**Show.** An instructor selects a fictional branch interaction during a shipping interruption (P7). Voice Live or text simulates a customer. Azure AI Search supplies the current procedure. A trainer sees quoted dialogue beside the relevant rule and can reject the feedback. No employee scoring, profiling or personnel decisions.

**Challenge.** Compare missed procedural steps with a scripted role-play, reviewed by trainers. If the only novelty is an avatar, drop it. Reuse #5's scenario rather than building a second rule base.
