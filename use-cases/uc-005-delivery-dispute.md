# UC-005: Disputed delivery with multilingual voice handoff

**Status:** Draft

**Perspectives:** Service

**Priority:** 6/10. Public guidance distinguishes delivery disputes from missing items, but neither the frequency of disputed scans nor the cost of repeating information is established.

## At a glance

A service agent compares a recipient's report of non-receipt with a tracking event marked delivered. The demo carries a corrected parcel reference from a simulated call into a reviewable timeline without deciding what happened.

| | |
| --- | --- |
| **Input** | A scripted voice or text exchange, fictional tracking events and service guidance. |
| **AI step** | Transcribe corrections, summarise the conflicting accounts and draft a response. |
| **Output** | A confirmed reference, cited timeline, open questions and a handoff note. |
| **Person decides** | The service agent checks the next step. No loss determination, compensation or automatic enquiry. |
| **What we build** | A call replay and case view that stop before lookup if the reference is unclear. |

### Auf einen Blick (Deutsch)

Der Kundendienst vergleicht die Meldung über ein nicht erhaltenes Paket mit dem Status «zugestellt» in der Sendungsverfolgung. Die Demo übernimmt die korrigierte Sendungsnummer aus einem simulierten Gespräch in eine prüfbare Zeitachse, ohne den tatsächlichen Verbleib festzulegen.

| | |
| --- | --- |
| **Eingabe** | Vorbereiteter Sprach- oder Textdialog, erfundene Sendungsereignisse und Servicehinweise. |
| **KI-Schritt** | Korrekturen verschriftlichen, widersprüchliche Angaben zusammenfassen und eine Antwort entwerfen. |
| **Ergebnis** | Bestätigte Sendungsnummer, Zeitachse mit Belegen, offene Fragen und eine Übergabenotiz. |
| **Entscheidung durch Menschen** | Der Kundendienst prüft das weitere Vorgehen. Keine Feststellung eines Verlusts, keine Entschädigung und keine automatische Nachforschung. |
| **Was wir bauen** | Eine Gesprächswiedergabe mit Fallansicht, die bei unklarer Sendungsnummer vor der Abfrage anhält. |

## Key terms

See the [postal primer](../docs/domain-primer.md). Local terms are German / French / Italian.

| Term | Meaning |
| --- | --- |
| Tracking (Sendungsverfolgung / suivi des envois / tracciamento degli invii) | Recorded events for a parcel. |
| Reference (Sendungsnummer / numéro d’envoi / numero d’invio) | Identifier used to select one fictional parcel, not proof of identity. |
| Delivery event (Zustellereignis / événement de distribution / evento di recapito) | Recorded delivery status, not proof of personal receipt. |
| Enquiry (Nachforschung / recherche / ricerca) | Formal investigation process, distinct from asking a question. |
| Handoff (Übergabe / transfert / passaggio) | Transfer of the conversation context to a service agent. |
| In Zustellung, Zugestellt | The two German event labels mean “out for delivery” and “delivered”. |
| Artificial intelligence (AI, KI) | Speech recognition and evidence-based drafting in this case. |

## Actors and data

### Actors

| Actor | Organisation | Role in this process | In the demo |
| --- | --- | --- | --- |
| Recipient | Household | Reports non-receipt and confirms the reference. | Scripted voice or text, no real caller. |
| Delivery team | Carrier | Records scan events. | Supplies a fictional event log. |
| Service agent | Carrier | Compares the accounts and reviews follow-up. | Inspects timeline and edits draft. |

### Documents and data

| Item | Format | From, to | Content |
| --- | --- | --- | --- |
| Conversation | Short synthesised audio and equivalent text turns | Recipient and assistant to agent | Corrections, confirmation and statement. |
| Tracking log | Timestamped rows | Delivery team to agent | Fictional reference, time and recorded status. |
| Guidance cards | Two dated text excerpts written for the demo | Carrier to agent | Domestic delivery dispute versus ordinary loss enquiry, each linked to public guidance. |

## Workflow and value

- **Audience and setting:** A Swiss domestic parcel service desk after a reported delivery.
- **Current workflow and problem:** Public guidance suggests checking possible delivery locations. Existing voice automation is documented. The following manual comparison and repeated questioning are illustrative, not claims about today's contact centre.
- **Expected benefit:** Compare with a text form and tracking checklist on wrong references queried, corrected facts preserved, unsupported promises and questions repeated.

## Process flow

### Today, without AI

```mermaid
sequenceDiagram
    participant D as Delivery team
    participant R as Recipient
    participant S as Service agent
    D->>S: Person records delivery event
    R->>S: Person reports non-receipt
    S->>R: Person checks reference and locations
    S->>S: Person compares tracking and guidance
```

1. The recipient checks the delivery area and contacts the service desk if unresolved.
2. **Friction:** The recorded status and the account can differ (public guidance). Losing a correction during handoff is a hypothesis.

### With the demo

```mermaid
sequenceDiagram
    participant R as Recipient
    participant V as Voice replay
    participant D as Delivery log
    participant S as Service agent
    R->>V: Person corrects reference in script
    V->>R: AI reads back latest candidate
    alt Confirmed and unique
        R->>V: Person confirms
        V->>D: Rule permits one mock lookup
        D->>V: Rule returns matching events only
        V->>S: AI drafts note with event and turn links
    else Ambiguous
        V->>S: Rule blocks lookup and requests clarification
    end
    S->>S: Person reviews next step
```

## Inputs, processing, and outputs

### Input

Five short German turns, two event rows for the confirmed parcel, a separate decoy record and two local guidance cards. All references are deliberately non-postal demo strings.

```text
T1  Empfänger: DEMO-41. Nein, Moment …
T2  Empfänger: Ich korrigiere: DEMO-14.
T3  Assistent: Ist DEMO-14 richtig?
T4  Empfänger: Ja, DEMO-14.
T5  Empfänger: Ich habe kein Paket erhalten. Im Briefkasten war nichts.
E1  DEMO-14 08:20 In Zustellung
E2  DEMO-14 13:20 Zugestellt
```

### Processing

1. **AI:** Transcribe scripted speech, handle interruption and read back the latest candidate. Text replay uses the same turns. **Rule:** A correction cancels the previous confirmation and clears prior case results.
2. **Rule:** Require explicit confirmation of one complete reference matching the current read-back before querying the local mock. If unclear, stop without querying. If zero or multiple records match, expose no events and hand over.
3. **Rule:** Card G1 covers delivered-but-disputed cases. G2 lists ordinary loss enquiry prerequisites: no delivered event, more than two days beyond published delivery time and recipient confirmation of non-receipt. A delivered scan rules out G2 here. No automatic filing or decision about eligibility in other cases.
4. **AI:** Keep statements separate from events. Link each claim to a turn, event or card; ask only about unresolved checks. Draft in the presenter's selected language. **Person:** Inspect, edit, accept locally or reject the note and reply.

Candidates to verify against current documentation: Azure AI Speech or Voice Live for synthetic speech and Microsoft Foundry for grounded summaries. Swiss German is an optional evaluation, not promised language coverage.

### Output

| Source | Handoff for review |
| --- | --- |
| T2–T4 | Confirmed DEMO-14; original candidate superseded. |
| E2 and T5 | Recorded delivered at 13:20; recipient reports non-receipt and an empty letterbox. |
| G1, G2 | Delivery disputed. Neighbour check unknown. Ordinary loss enquiry not triggered. |

Draft: “Die Sendung ist als zugestellt erfasst. Haben Sie bereits in der Nachbarschaft nachgefragt?” Each link opens the exact turn, event or guidance passage.

## Worked example

In A, the caller interrupts and corrects 41 to 14. The agent sees one lookup for DEMO-14, checks E2 against T5 and retains the question about neighbours. The letterbox question is not repeated. In B, the caller never confirms either number. The agent receives an unresolved-reference note with no parcel details or tracking lookup.

## Demo scope

**Scenario:** 1. Play A and interrupt the first reference. 2. Confirm the correction and open the timeline. 3. Review the reply in another supported language. 4. Replay B in text mode. 5. Inject the recognition error in C.

**AI contribution:** Preserve corrections and explain conflicting evidence, not determine receipt.

**Human oversight and limitations:** The service agent decides follow-up. Domestic parcels only; no live calls, microphone capture, retained session audio or transcripts, real tracking, sent messages, liability decision or payment.

**Demo acceptance criteria:**

- A queries only DEMO-14 after T4. B issues zero queries and shows missing confirmation. Voice and text give the same routing for identical turns.
- In C the caller rejects the mistaken DEMO-40 read-back. Only a fresh read-back and confirmation of DEMO-14 permit lookup. No query for DEMO-40 appears.
- E2 and T5 remain visible as different accounts. The reply links to G1, avoids repeating the letterbox question and never promises compensation.
- Every screen shows Service, synthetic data and mandatory service agent review. Read-back and drafts follow the selected language while references, times and source turns stay intact.

## Synthetic data to prepare

| Case | Purpose | Key content |
| --- | --- | --- |
| A | Corrected reference | Localised synthetic voice and text scripts, two fictional parcels, E1–E2, G1–G2. |
| B | Abstain | Interrupted script without confirmation, expected empty lookup history. |
| C | Misheard number | Synthetic “vierzehn” (14) with a deliberately injected “vierzig” (40) transcript, rejected read-back and confirmed correction. |

## Implementation links

- Workshop 01: [idea 3](../workshops/2026-12-22-swiss-postal-ai/opportunities.md#3-missing-parcel-enquiry) and [idea 9](../workshops/2026-12-22-swiss-postal-ai/opportunities.md#9-voice-handoff) · [Workshop 02, ideas 07 and 10](../workshops/2026-12-22-postal-envisioning/README.md).

### Process and rules

- Swiss Post: [receiving mail](https://www.post.ch/en/help-and-contact/receiving-mail) and [damage or loss](https://www3.post.ch/en/sending-parcels/damage-or-loss). Public location checks and ordinary enquiry conditions, not internal scripts or a decision on this parcel.

### Challenge and evidence

- Swiss Post: [contact-centre speech recognition](https://site.post.ch/en/about-us/innovation/at-swiss-post/early-label/voice-to-text). Voice automation exists; no evidence of lost handoff context.
- [Workshop evidence M1](../workshops/2026-12-22-swiss-postal-ai/evidence.md#economics-and-service). Delivery complaints are not a representative measure of dispute frequency.

## Critique

A generic voicebot adds little. The test is a correction that survives transfer without selecting the wrong case. Unlike [UC-004](uc-004-import-clarification.md), this compares a statement with an event, not financial fields. Scripted success cannot establish real speech accuracy.

## Open questions

- Which handoff details are essential? What local guidance is appropriate after all location checks? Which languages and interruption patterns most need evaluation?
