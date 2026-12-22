# Hub profile

**Status:** Not configured

Discovery is in progress. The [first workshop](../workshops/2026-12-22-swiss-postal-ai/README.md) suggests workflows, not agreed perspectives. Complete the `setup-hub` review before creating specifications, fixtures or code. Confirm the rules, domain primer and remaining design choices then.

## Identity

| Setting | Value |
| --- | --- |
| Hub name | Azure AI Demo Hub for Swiss Postal Services |
| Industry | Postal services and logistics |
| Country or region | Switzerland (not an Azure deployment region decision) |
| Audience | Software engineers, data scientists, product managers and technical and business stakeholders |
| Domain primer | Not written |
| Purpose statement | Explore current Azure AI and machine learning capabilities through credible postal workflows, showing both the potential and the limits of each approach. |

## Perspectives

Deferred until we select workflows. For each perspective record a stable ID, name, represented users, reviewing roles, accent token and label in each supported language. The audience, sign-in role and visual theme are not workflow perspectives.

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
| Data protection law and sector rules | Review Swiss data protection, postal confidentiality and applicable sector rules during setup. |
| Preferred official sources | Confirm during setup; see the [workshop evidence](../workshops/2026-12-22-swiss-postal-ai/evidence.md). |
| Data that must never appear, even de-identified | Real records, personal or customer data, mail contents, labels, tracking histories, recordings, staff data or non-public operational information. Fabricate all demo inputs. |
| Real organizations that must not be named in fixtures | Use fictional organisations only. Public sources may be attributed in research. |
| Decisions AI must never make on its own | No operational decisions. A qualified person reviews all suggestions. Confirm workflow-specific exclusions during setup. |
| Demo disclaimer | Synthetic data only. Not for production use or operational decisions. |

## Access and work tracking

| Setting | Value |
| --- | --- |
| Who may sign in (HUB-011) | Only individually onboarded users of the demo tenant assigned the Presenter role. A public repository does not grant application or API access. |
| Issue tracking | GitHub organisation issue types Feature, Task and Bug, with scope labels |

## Visual character

| Setting | Value |
| --- | --- |
| Character | [HUB-014](hub-requirements.md#hub-014-presentation-theme-switch): standard Azure and a Swiss Post-inspired presentation mode instead of a light/dark switch. Use an original Swiss postal treatment with yellow surfaces, dark type and clear navigation. No third-party logos, copied assets or suggestion of an official service. |
| Signature accent and perspective accents | Final tokens and accessible contrast pairs to be confirmed during setup; theme and perspective must remain independent. |
| Imagery theme and UI density priority | Choose with the first workflows. |
