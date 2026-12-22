# UC-001: Parcel centre incident coordination

**Status:** Draft

**Perspectives:** Operations

**Priority:** 6/10. Linked centres make continuity relevant, but public information does not establish how often plans go stale during an incident.

## At a glance

An incident lead compares recovery options after a confirmed sorting stoppage and catches a notice made obsolete by a capacity update. The demo shows what each agent passed on and what a person must recheck.

| | |
| --- | --- |
| **Input** | Confirmed line stoppage, departure list, transport and staffing limits, two centre updates. |
| **AI step** | Separate agents summarise the incident, explain checked options and draft an internal notice. |
| **Output** | A timeline, feasible and rejected options, and a versioned notice. |
| **Person decides** | The incident lead reviews the response and wording. Nothing is dispatched or sent. |
| **What we build** | A coordination board that withdraws a proposal when its evidence changes. |

### Auf einen Blick (Deutsch)

Nach einem bestätigten Stillstand der Sortierlinie vergleicht die Einsatzleitung Handlungsoptionen. Eine neue Kapazitätsmeldung macht einen Mitteilungsentwurf ungültig. Die Demo zeigt, welche Angaben die Agenten weitergeben und was erneut geprüft werden muss.

| | |
| --- | --- |
| **Eingabe** | Bestätigter Stillstand, Abfahrtsliste, Transport- und Personalgrenzen sowie zwei Meldungen eines Zentrums. |
| **KI-Schritt** | Einzelne Agenten fassen den Vorfall zusammen, erklären geprüfte Varianten und entwerfen eine interne Mitteilung. |
| **Ergebnis** | Zeitachse, zulässige und verworfene Optionen sowie eine versionierte Mitteilung. |
| **Entscheidung durch Menschen** | Die Einsatzleitung prüft Vorgehen und Wortlaut. Die Demo löst weder Transporte noch Mitteilungen aus. |
| **Was wir bauen** | Eine Einsatzübersicht, die einen Vorschlag zurückzieht, sobald sich seine Grundlage ändert. |

## Key terms

See the [postal primer](../docs/domain-primer.md). Local terms are German / French / Italian.

| Term | Meaning |
| --- | --- |
| Parcel centre (Paketzentrum / centre colis / centro pacchi) | Site where parcels are grouped by destination. |
| Sorting line (Sortierlinie / ligne de tri / linea di smistamento) | Equipment grouping parcels for onward movement. |
| Incident lead (Einsatzleitung / direction des opérations / direzione delle operazioni) | Person coordinating responses to a confirmed disruption in this scenario. |
| Transfer (Verlagerung / transfert / trasferimento) | Sending a batch to another centre for processing. |
| Cut-off (Annahmeschluss / heure limite / termine di accettazione) | Latest time the receiving centre accepts a batch in the exercise. |
| Artificial intelligence (AI, KI) agent | Model given a bounded task, selected tools and evidence, not operational authority. |
| Revision (Version / version / versione) | Snapshot identifier shared by facts, proposals and review decisions. |
| Shift desk (Schichtleitung / responsable de quart / capoturno) | Local team confirming which loads are affected. |
| Network desk (Netzdisposition / planification du réseau / pianificazione della rete) | Team reporting other centres' available resources. |
| Hold (Zurückhalten / mise en attente / attesa) | Leave the batch where it is for human reassessment. |
| Plätze, Fahrzeug, Team, Annahme | The German resource fields give receiving slots, vehicle space, crew availability and acceptance deadline. |

## Actors and data

### Actors

| Actor | Organisation | Role in this process | In the demo |
| --- | --- | --- | --- |
| Shift desk | Origin centre | Confirms stoppage and affected load. | Supplies incident card. |
| Network desk | Carrier | Reports receiving capacity and available transport and staff. | Supplies updates. |
| Incident lead | Carrier | Reviews options and coordinates communication. | Uses board and review controls. |

### Documents and data

| Item | Format | From, to | Content |
| --- | --- | --- | --- |
| Incident and departure sheet | One text card and two table rows | Shift desk to lead | Line, time, affected departures, waiting parcels. |
| Resource snapshot | Two timestamped rows | Network desk to lead | Receiving limit, van space, crew availability, departure, travel and deadline. |
| Review record | Versioned text | Lead to simulated desks | Proposed response, reason, sources and review status. |

## Workflow and value

- **Audience and setting:** Incident leads coordinating a Swiss parcel network before departure.
- **Current workflow and problem:** Centres collaborate. In the assumed workflow the shift desk identifies affected departures, the network desk checks spare resources and the lead copies the agreed option into a notice. If capacity changes, the notice may still describe an impossible transfer. These handoffs are not documented internal practice.
- **Expected benefit:** Compare with a shared checklist on time to spot an invalid assumption and number of obsolete proposals left reviewable.

## Process flow

### Today, without AI

```mermaid
sequenceDiagram
    participant S as Shift desk
    participant L as Incident lead
    participant N as Network desk
    S->>L: Person confirms stoppage and departures
    N->>L: Person reports capacity
    L->>L: Person checks constraints and writes notice
    N->>L: Person revises availability
    L->>S: Person revises response
```

1. The lead identifies the batch and compares limits.
2. **Friction:** A later update may invalidate a draft in another channel (assumption).

### With the demo

```mermaid
sequenceDiagram
    participant S as Shift desk
    participant N as Network desk
    participant A as Agents and rules
    participant L as Incident lead
    S->>A: Person confirms impact
    N->>A: Person supplies resource snapshot
    A->>L: AI summary and rule-checked alternatives
    L->>A: Person selects option for drafting
    A->>L: AI draft with revision
    N->>A: Person reports changed capacity
    A->>L: Rule invalidates old draft and selection
    L->>L: Person reviews new options
```

## Inputs, processing, and outputs

### Input

One fictional German incident and two resource revisions on the same day. All times are local. Loads are indivisible; available slots already account for handling time.

```text
I1 17:00 Linie A steht, bestätigt. D1: 180 Pakete betroffen. D2: nicht betroffen.
R1 17:02 Ziel Nord: 200 Plätze, Fahrzeug: 190, Team: ja, Abfahrt 17:15, Fahrt 30 min, Annahme bis 18:00.
R2 17:08 Ziel Nord: 120 Plätze. Alle anderen Angaben unverändert.
```

### Processing

1. **Rule:** Require explicit confirmation and one current snapshot. Missing or conflicting fields block recommendations. Join by incident and departure, never infer a stopped line from a model.
2. **AI:** The intake agent summarises I1 with field links. The planning agent requests the feasibility check on the selected revision.
3. **Rule:** For the demo transfer, require an available crew, a future departure, arrival by cut-off and at least the full load in both limits. Always show holding for reassessment without promising timely delivery.
4. **AI:** Explain the returned reason codes. **Person:** Select or reject an option. **AI:** A communications agent drafts only from the selected option and its evidence.
5. **Rule:** On revision, invalidate selection, review and draft, including late responses from earlier revisions. **Person:** Review, edit or reject the fresh notice locally.

Candidates to verify: Microsoft Foundry agents for the three tasks and Azure Container Apps for the rule service.

### Output

| Revision | Transfer | Internal draft |
| --- | --- | --- |
| R1 | Eligible: 180 ≤ 190, arrival 17:45 | “Proposed transfer of D1 to North.” |
| R2 | Blocked: 60 places short | “D1 awaiting review. No full transfer available.” |

Open each figure to see I1, the resource row and arithmetic. Inspect each agent's input references and result, not hidden reasoning.

## Worked example

The lead selects the R1 transfer for a draft. R2 arrives before review. The board retires the draft, shows `180 − 120 = 60` and leaves D2 unaffected. The lead selects hold and edits the R2 notice. No message leaves the demo. If crew availability is absent, even 200 places cannot establish feasibility: ask the desk, never invent a team.

## Demo scope

**Scenario:** 1. Open I1 and inspect the handoffs. 2. Select transfer and inject R2. 3. Try reviewing the stale draft, then review hold. 4. Replay with the crew field missing.

**AI contribution:** Evidence-linked summaries, alternative explanations and draft text. No diagnosis, staffing assignments or operational commands.

**Human oversight and limitations:** The incident lead owns the response. No physical actions, roster changes or public communications.

**Demo acceptance criteria:**

- Only D1 is affected. R2 removes transfer and prevents review of R1 even if its draft arrives late.
- Each claim opens the exact revision and fields; unknown crew status blocks transfer. Rejecting a draft leaves it unsent.
- Every screen shows Operations, synthetic data and the need for incident lead review. Drafts identify the reviewing role and follow the selected language without changing numbers.

## Synthetic data to prepare

| Case | Purpose | Key content |
| --- | --- | --- |
| A | Stale proposal | I1, both departures, R1 and R2, delayed R1 response. |
| B | Handover | Same I1 and R1 without crew confirmation. |

## Implementation links

- [Workshop 02, idea 01](../workshops/2026-12-22-postal-envisioning/README.md); [Workshop 01](../workshops/2026-12-22-swiss-postal-ai/README.md) provides the capacity comparison in idea 1. Idea 5 is a contrasting digital outage, not part of this spec.

### Process and rules

- Swiss Post: [Wallisellen centre](https://site.post.ch/de/ueber-uns/medienstelle/medienmitteilungen/in-wallisellen-sortiert-die-post-neu-pakete-und-dies-mit-modernster-roboter-technik). Establishes coordination between centres, not emergency routing rules.

### Challenge and evidence

- Swissinfo: [Frauenfeld capacity during renovation](https://www.swissinfo.ch/ger/baustart-f%c3%bcr-neues-regionales-paketzentrum-der-post-in-frauenfeld/91589240). Planned continuity measures, not evidence of unplanned failure rates or AI benefits.

## Critique

A versioned planning board alone may solve the problem. Compare it with the agents before adding complexity. Reuse the transfer checks from [UC-003](uc-003-peak-planning.md), but start with confirmed disruption, not a forecast. The key test is whether the handoffs preserve the right evidence revision through to the reviewed notice.

## Open questions

- Who confirms a loss of capacity and how long is a receiving offer valid? Can real batches split, and what is the safe fallback when desks disagree?
