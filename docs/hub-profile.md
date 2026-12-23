# Hub profile

**Status:** Configured

The [envisioning workshop](../workshops/2026-12-22-postal-envisioning/README.md) selects the first workflows. This profile and the [hub requirements](hub-requirements.md) describe the demonstration, not operational policy. See the [primer](domain-primer.md) for industry context.

## Identity

| Setting | Value |
| --- | --- |
| Hub name | Azure AI Demo Hub for Swiss Postal Services |
| Industry | Postal services and logistics |
| Country or region | Switzerland (not an Azure deployment region decision) |
| Preferred Azure location | Switzerland North for hosting and demo processing. Check each service and deployment type separately under [HUB-016](hub-requirements.md#hub-016-processing-locations). |
| Audience | Software engineers, data scientists, product managers and technical and business stakeholders |
| Presentation devices | Laptops. Mobile phones and tablets are out of scope. |
| Domain primer | [Swiss postal services](domain-primer.md), draft for review |
| Purpose statement | Explore current Azure AI and machine learning capabilities through credible postal workflows, showing both the potential and the limits of each approach. |

## Perspectives

These describe whose work is on screen, not who signs in. A voice caller is a simulated participant, not a separate login or reviewer.

| ID | Name | Who it represents | Typical reviewing roles | Accent |
| --- | --- | --- | --- | --- |
| `operations` | Operations | Teams planning and running the parcel network | Incident lead, maintenance engineer, parcel planner | `--persp-a` |
| `service` | Service | Teams resolving consignment and document exceptions | Clearance specialist, service agent | `--persp-b` |

| Language | Operations | Service |
| --- | --- | --- |
| German | Betrieb | Kundenservice |
| French | Exploitation | Service à la clientèle |
| Italian | Esercizio | Servizio clienti |
| English | Operations | Service |

## Languages and formats

| Setting | Value |
| --- | --- |
| Supported languages | German, French, Italian and English |
| Default language | German |
| Date and time | `dd.mm.yyyy`, 24-hour |
| Numbers and currency | Swiss formats, CHF |
| Spelling conventions | Swiss Standard German, `ss` instead of `ß` |
| Local-language summary | English specifications with a Swiss Standard German “At a glance” |
| Local-language terms | Swiss postal terminology in German, French and Italian |

## Rules and data protection

| Setting | Value |
| --- | --- |
| Data protection law | Swiss Federal Act on Data Protection (FADP; DSG, LPD). |
| Sector rules to respect | Postal Services Act and Ordinance, postal confidentiality, universal service and applicable customs procedures. Check current scope per workflow; never infer permissions from public examples. |
| Preferred official sources | Fedlex, Federal Data Protection and Information Commissioner, Federal Office of Communications, PostCom, Federal Office for Customs and Border Security and published operator procedures. See [primer sources](domain-primer.md#sources). |
| Data that must never appear, even de-identified | Real records, personal or customer data, mail contents, labels, tracking histories, recordings, staff data or non-public operational information. Fabricate all demo inputs. |
| Real organizations that must not be named in fixtures | Use fictional organisations only. Public sources may be attributed in research. |
| Decisions AI must never make on its own | No dispatch, staffing, maintenance release, safety decision, customs valuation or clearance, delivery or loss determination, liability, compensation, employee evaluation or external communication. The assigned specialist reviews every proposal; the hub never acts on live systems. |
| Demo disclaimer | Synthetic data only. Not for production use or operational decisions. |

## Access and work tracking

| Setting | Value |
| --- | --- |
| Who may sign in (HUB-011) | Only individually onboarded users of the demo tenant assigned the Presenter role. A public repository does not grant application or API access. |
| Issue tracking | GitHub organisation issue types Feature, Task and Bug, with scope labels |

## Operating limits

Owner decisions of 22 December 2026. See [HUB-017](hub-requirements.md#hub-017-cost-ceiling-and-idle-friendly-hosting) and [HUB-018](hub-requirements.md#hub-018-minimal-usage-data).

| Setting | Value |
| --- | --- |
| Monthly cost ceiling | CHF 1,000 across the hub. A budget notification is an alert, not a spending cap. |
| Availability | The hosted app scales to zero when idle, and presenters warm it up before a session. A cold start is acceptable. Access is HTTPS only. |
| Usage data and logging | No product analytics, saved interactions or content logging. Application diagnostics hold aggregate counts, error categories and timings only. This is a demonstration, not a production service. |

## Visual character

| Setting | Value |
| --- | --- |
| Character | [HUB-014](hub-requirements.md#hub-014-presentation-theme-switch): standard Azure and a Swiss Post-inspired presentation mode instead of a light/dark switch. Use an original Swiss postal treatment with yellow surfaces, dark type and clear navigation. No third-party logos, copied assets or suggestion of an official service. |
| Signature accent and perspective accents | `--signature` Swiss red `#DA291C`; `--persp-a` teal `#00695C`; `--persp-b` violet `#5C2D91`. Keep perspective independent of theme. Use dark text on postal yellow, not yellow text on white. |
| Imagery theme and UI density priority | Alpine delivery routes, unbranded parcels and sorting equipment. Keep event times, quantities, confidence ranges and source fields readable side by side. |
