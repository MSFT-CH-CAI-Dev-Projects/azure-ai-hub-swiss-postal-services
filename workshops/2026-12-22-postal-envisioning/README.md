# Workshop 02 | What could postal teams do with Azure AI?

**English** · [Deutsch](README.de.md) · [All workshops](../README.md) · [Workshop 01 evidence](../2026-12-22-swiss-postal-ai/evidence.md)

**22 December 2026 · Envisioning, not an operator roadmap.** These 20 ideas include the ten earlier research questions, not 20 additional projects. Numbers are local to this workshop. The last column maps to earlier ideas (W1) and to the first five drafts. A dash means no direct earlier match. Unselected ideas remain open for discussion.

**How to read the scores.** These are editorial estimates of demo potential out of 10: business relevance (30%), novelty (25%), breadth of Azure capabilities (20%), storytelling (15%) and reuse (10%) inform judgement, not a measured return. The separate [discovery scores](../2026-12-22-swiss-postal-ai/README.md) reflect public evidence; [catalog priorities](../../use-cases/README.md) estimate the need for the narrower workflow. A high demo score is not proof of an unmet need.

**Evidence key:** **D** documented context or friction (see W1 source keys); **A** analogy to a [reviewed pattern](../2026-12-22-swiss-postal-ai/reuse.md); **V** speculative scenario. All inputs below are invented. Models advise; people decide. Technologies are candidates, not commitments.

| Idea | Demo /10 | Input → processing → result for review | Basis · earlier idea · draft |
| --- | ---: | --- | --- |
| 01 Incident coordination | 10 | A line alert, affected departures and capacity updates → Foundry agents compare responses against rules → an incident lead reviews a revised plan and message. | A · W1 1, 5 (related) · [UC-001](../../use-cases/uc-001-incident-coordination.md) |
| 02 Parcel centre digital twin | 10 | A 3D layout, parcel flows and simulated sensors → run a capacity simulation with an outage and 35% higher arrivals → a planner compares queues, not a validated model of a real site. | V · — |
| 03 Predictive maintenance and diagnosis | 9 | Motor readings, throughput and service notes → compare a reference run and investigate anomalies → an engineer sees competing explanations. Start with diagnosis, not remaining lifetime. | A · W1 7 · [UC-002](../../use-cases/uc-002-sorter-investigation.md) |
| 04 Import clarification | 9 | Declaration, invoice and payment evidence → extract multilingual fields and check totals → a specialist reviews discrepancies and a draft question. | D (P4, P5, P11) · W1 2 · [UC-004](../../use-cases/uc-004-import-clarification.md) |
| 05 Volume and capacity planning | 9 | Arrival history, calendar, scans and free capacity → forecast a range with Azure Machine Learning and test alternatives → a planner reviews likely overflow and options. | D (P1, P2) · W1 1 · [UC-003](../../use-cases/uc-003-peak-planning.md) |
| 06 Dynamic delivery routes | 9 | Stops, time windows, road closure and vehicle limits → estimate travel times and optimise feasible routes → dispatch compares maps, distance and late stops. | D (P2, planning only) · — |
| 07 Multilingual voice service | 9 | Scripted calls with interrupts and corrections → Voice Live reads back references and prepares a handoff → a service agent checks unresolved details. Dialect support needs testing. | D (P9, voicebot exists) · W1 9 · [UC-005](../../use-cases/uc-005-delivery-dispute.md) |
| 08 Parcel damage intake | 9 | Parcel and padding images plus a report → identify visible changes and missing views → a reviewer requests better evidence without inferring liability. | D (P6, T2) · W1 8 |
| 09 Field voice assistant | 9 | A courier dictates a blocked entrance and supplies a scan → retrieve guidance and structure the note → the courier corrects a draft, distinct from an inbound call. | A · — |
| 10 Tracking investigation | 8 | Scan history and a recipient statement → reconstruct the timeline and check prerequisites → a service agent reviews a contradiction and reply. Same case as 07. | D (M1, P6) · W1 3 · [UC-005](../../use-cases/uc-005-delivery-dispute.md) |
| 11 Management discussion partner | 8 | Fictional investment papers → discuss assumptions and counterarguments by voice with page citations → a manager approves a personal note, not an investment recommendation. | A · — |
| 12 Electric fleet charging | 8 | Battery levels, route needs, unavailable chargers and power limits → predict demand and compare schedules → a depot planner reviews readiness and peak load. | V (P8 establishes fleet only) · — |
| 13 Warehouse inventory | 8 | Shelf images, stock records and orders → compare observed and expected counts and forecast demand → warehouse staff review recounts and storage options. | V · — |
| 14 Branch role-play | 8 | A procedure, language and difficult enquiry → an avatar plays the customer and links dialogue to a rubric → a trainer reviews feedback, never an employee score. | A · W1 10 |
| 15 Postal network simulation | 8 | Fictional population, locations, hours and costs → model channel demand and calculate travel times → planners compare access in underserved areas, not closure decisions. | D (M1–M4) · W1 4 |
| 16 Infrastructure inspection | 8 | Repeated locker, loading bay or building images → match comparable views and highlight changes → a specialist reviews inspection points, never a safety release. | A · — |
| 17 Software modernisation | 8 | Fictional tariff application, interfaces and tests → coding agents explain dependencies and propose a refactor → engineers review a diff and regression results. | V · — |
| 18 Customer feedback | 7 | Invented multilingual reviews, surveys and chats → cluster topics and detect shifts → product teams inspect trends and representative excerpts, not assumed causes. | V · — |
| 19 IT service interruption | 7 | Label-service outage, tickets and procedures → group reports and apply product-specific fallbacks → support reviews affected services and notices. Unlike 01, the problem is a digital dependency. | D (P7) · W1 5 |
| 20 Vehicle procurement | 6 | Orders, promised dates, retirements and demand → estimate delivery windows → fleet planners compare reserves and potential shortfalls, not charging schedules. | D (P8, no proven shortage) · W1 6 |

## Selection and possible Azure components

**Selected:** 01, 03, 04 and 05 are distinct new workflows. 07 is the voice entry point to 10, not a second investigation. No earlier spec covered them. **Awaiting selection:** 02, 06, 08, 09 and 11–20 are 14 separate candidates, not delivery commitments. Revisit them after the first reviews rather than treating them as rejected or parked.

| Ideas | Technology to explore | Comparison that matters |
| --- | --- | --- |
| 01, 11, 19 | Microsoft Foundry agents and Azure AI Search | Can someone trace a changed assumption faster than with a checklist and search? |
| 02, 05, 06, 12, 15, 20 | Azure Machine Learning for demand or time estimates; Azure Maps for geographic scenarios | Use the same simulator or optimiser with simple historical estimates. A model must not override constraints. |
| 03, 08, 13, 16 | Numerical tools or vision models in Foundry, paired with comparable earlier readings or views | Can the reviewer distinguish a change from a bad sensor or camera angle? |
| 04, 10, 18 | Azure AI Document Intelligence for scans; Azure AI Search and language models for evidence | Compare with required fields, event filters or keyword search. Check what happens when evidence is missing. |
| 07, 09, 14 | Azure AI Speech or Voice Live; optional training avatar | Replay the same exchange as text. Does speech preserve a correction? |
| 17 | Coding agent with a fictional application and isolated Azure test environment | Compare behaviour against the unchanged application's test suite before accepting a patch. |

## One incident, several ways to explore it

At a fictional centre, **05** forecasts a peak. **02** could visualise the queues. **03** examines a sensor anomaly; only a person can confirm loss of capacity. **01** coordinates transport, staffing and draft notices. **06** could show revised routes and **11** a leadership briefing. **07 + 10** show the service desk handling a separate disputed delivery: the incident does not prove what happened to an individual parcel. **04** works independently as a border-document story.

For the first set, prioritise **five different decisions**, not the five highest scores. A 3D simulation needs a credible model before its visual appeal justifies a separate demo. Voice and tracking share one case. Reuse the timeline, evidence viewer and approval interaction, not another project's data or assets. For each idea, compare with the simplest credible alternative and include a case where the right response is to stop.
