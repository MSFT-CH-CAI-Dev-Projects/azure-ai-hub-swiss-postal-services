# Swiss postal services: a primer for engineers

**Status:** Draft for review · 22 December 2026

Follow one parcel through the [draft workflows](../use-cases/README.md). The sequence is a simplified teaching model, not an operator's internal architecture. A scan is evidence of a recorded event, not conclusive proof of receipt. A model output is not an event.

## Big picture

A sender buys carriage in this illustrative flow. A carrier sorts and delivers the parcel. For imported goods the carrier may need more information before customs processing can proceed. Charges depend on the arrangement. Recipient enquiries and the physical flow of goods are separate processes.

```mermaid
flowchart LR
    S["Sender"] -->|"Parcel, postage and declaration if applicable"| O["Carrier operations"]
    O -->|"Import documents when required"| C["Clearance specialist"]
    C -->|"Declaration"| A["Customs authority"]
    A -->|"Customs response"| C
    C -->|"Request for evidence or applicable charges"| R["Recipient"]
    R -->|"Supporting evidence or payment if due"| C
    O -->|"Delivery"| R
    O -->|"Tracking events"| H["Service agent"]
    R -->|"Enquiry"| H
```

## Who is who

| Party | Role | Perspective in this hub |
| --- | --- | --- |
| Sender and recipient | Hand over or receive goods and supply evidence when needed. | None; fictional participants |
| Carrier's planning, incident and maintenance teams | Review volumes, available capacity and equipment observations. | `operations` |
| Carrier's clearance and customer teams | Ask for missing information and review disputes. | `service` |
| Customs authority | Administers customs procedures. A carrier's clarification is not an authority decision. | None |
| Federal Postal Services Commission (PostCom) | Supervises the postal market and reports on service quality. | None |

## How the core process works

1. **Sorting and onward transport.** A centre groups parcels by destination. Planners estimate arrivals and compare them with available processing time. The demo separates forecasting, engineering investigation and coordination: a high forecast does not prove a fault, and a suspected fault does not authorise a reroute.
2. **Import clarification.** If a declaration is insufficient, the recipient can be asked for value information and supporting documents. An order can cover multiple parcels. Compare evidence for the same parcel and cost basis before treating differing totals as a conflict.
3. **Delivery enquiry.** A recipient may report non-receipt despite a delivery event. Preserve both accounts. Do not assume that a disputed delivery qualifies for the ordinary missing-item process, or treat damage as loss.

## Rules and confidentiality

Swiss postal legislation frames universal service, including access and delivery quality. Targets change: historical measurements are not current rules. The Swiss data protection regulator explains that data protection law applies to AI processing of personal data. The hub adopts a stricter demonstration boundary: respect postal confidentiality by using no real mail, labels, addresses, identifiers, voice recordings or production extracts, even de-identified. Only fictional examples and human-reviewed proposals belong here. This overview is not legal advice.

## Glossary

| Term | Local-language term | Meaning |
| --- | --- | --- |
| Consignment | Sendung / envoi / invio | An item carried through the network; an order may contain several. |
| Parcel centre | Paketzentrum / centre colis / centro pacchi | Facility that sorts parcels for onward movement. |
| Import clearance | Importverzollung / dédouanement à l’importation / sdoganamento all’importazione | Customs processing of goods arriving from abroad. |
| Tracking | Sendungsverfolgung / suivi des envois / tracciamento degli invii | The recorded event history of an item. |
| Universal service | Grundversorgung / service universel / servizio universale | The nationwide basic service defined by postal legislation. |

## Sources

- Federal Office of Communications: [Postal services](https://www.bakom.admin.ch/en/postal-services). Policy and universal service, not site operations.
- PostCom: [legislation index](https://www.postcom.admin.ch/de/gesetzgebung). Links the Postal Services Act and Ordinance; check the effective text for each scenario.
- Federal Data Protection and Information Commissioner: [AI and data protection](https://www.edoeb.admin.ch/en/ai-and-data-protection). General guidance, not approval of a demo.
- [Workshop evidence register](../workshops/2026-12-22-swiss-postal-ai/evidence.md): M1 for supervision, P1–P3 for logistics, P4–P6 and P11 for import and enquiry procedures. Roles, thresholds and interfaces in the demos are illustrative unless explicitly sourced.
