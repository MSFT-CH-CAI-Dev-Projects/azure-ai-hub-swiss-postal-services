# Use case catalog

Looking for an idea that is not a spec yet? The complete **20-idea portfolio** is in Workshop 02 ([English](../workshops/2026-12-22-postal-envisioning/README.md) · [Deutsch](../workshops/2026-12-22-postal-envisioning/README.de.md)). Six ideas feed the five specs below: voice handoff and tracking investigation share UC-005. The other 14 remain workshop candidates.

Each use case has one canonical specification named `uc-NNN-short-name.md`, created from the [template](_template.md). Keep the ID stable if the title changes. Priority rates the real need of the hub's audience out of 10. Each spec's Critique section lists risks to watch for during implementation.

**How to read a spec.** Each spec starts with At a glance, an executive summary of the input, the AI step, the output, who decides, and what we build, in English and, if the hub profile sets one, a local language. It then explains its terms, actors, and documents, draws the process today and with the demo, and ends with a worked example, the synthetic data to prepare, the sources, and the critique. New to the industry? Read the [domain primer](../docs/domain-primer.md) first. The "In short" column repeats the At a glance idea in one sentence. Perspectives come from the [hub profile](../docs/hub-profile.md).

Describe the current agreed scope in the spec. Link to technical docs and source code instead of duplicating implementation details. Until a use case is Implemented, change its spec directly. After that, changes go through change request issues. The [implementation plans](../docs/implementation/README.md) describe how each demo is built, and the [hub requirements](../docs/hub-requirements.md) apply to every demo.

**Status:** Draft (being written), Scoped (passed the readiness check), Implemented (demo built and verified), or Retired.

| ID | Use case | In short | Perspectives | Priority | Status |
| --- | --- | --- | --- | --- | --- |
| UC-001 | [Parcel centre incident coordination](uc-001-incident-coordination.md) | An incident lead compares recovery options after a confirmed sorting stoppage and catches a notice made obsolete by a capacity update. | Operations | 6/10 | Draft |
| UC-002 | [Sorting line anomaly investigation](uc-002-sorter-investigation.md) | A maintenance engineer checks whether a temperature spike has support from other measurements. | Operations | 5/10 | Draft |
| UC-003 | [Peak-day parcel forecasting and capacity recovery](uc-003-peak-planning.md) | A parcel planner sees how a late inbound scan changes the risk of leaving parcels behind at the next departure. | Operations | 8/10 | Draft |
| UC-004 | [Import declaration clarification](uc-004-import-clarification.md) | A clearance specialist checks whether a declared amount covers one item or the whole parcel. | Service | 8/10 | Implemented |
| UC-005 | [Disputed delivery with multilingual voice handoff](uc-005-delivery-dispute.md) | A service agent compares a recipient's report of non-receipt with a tracking event marked delivered. | Service | 6/10 | Draft |
