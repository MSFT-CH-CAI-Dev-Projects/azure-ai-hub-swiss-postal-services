# Hub requirements

The spec of the hub itself. A [use case spec](../use-cases/README.md) says what one demo does. This file says what the whole hub and every demo in it must do or respect, for example languages, sign-in, design, and data rules. These are often called non-functional or general requirements.

- **IDs.** Each requirement has a stable `HUB-NNN` ID. Reference it in specs, implementation plans, issues, and pull requests. Never reuse an ID. Retire a requirement instead of deleting it.
- **Status.** Proposed (raised, not yet agreed), Agreed (in scope, every demo must meet it), Implemented (built and verified, with a link to the evidence), or Retired (no longer applies, with the reason).
- **Changes.** Until a requirement is Implemented, edit it here directly. After that, a change needs a change request issue with the label `hub`. Copilot handles both with the `hub-requirement` skill.
- **What, not how.** A requirement says what must be true and how we check it. How we build it is a [decision record](decisions/README.md). For example, "only our employees can sign in" is a requirement, and "use Microsoft Entra ID sign-in limited to our tenant" would be a decision.
- **Profile values.** Requirements refer to the values in the [hub profile](hub-profile.md), such as the languages, formats, and who may sign in, instead of repeating them.
- **Enforced in.** Each requirement names the Copilot instructions that make agents respect it. When a requirement changes, update those files in the same pull request.

## Overview

| ID | Requirement | Category | Status |
| --- | --- | --- | --- |
| [HUB-001](#hub-001-synthetic-data-only) | Synthetic data only | Data and privacy | Agreed |
| [HUB-002](#hub-002-demo-notice-on-every-screen) | Demo notice on every screen | Data and privacy | Agreed |
| [HUB-003](#hub-003-ai-output-is-decision-support) | AI output is decision support | AI behaviour | Agreed |
| [HUB-004](#hub-004-source-linked-ai-findings) | Source-linked AI findings | AI behaviour | Agreed |
| [HUB-005](#hub-005-supported-languages) | Supported languages | Languages and perspectives | Agreed |
| [HUB-006](#hub-006-visible-perspective) | Visible perspective | Languages and perspectives | Agreed |
| [HUB-007](#hub-007-deliberately-designed-ui) | Deliberately designed UI | User experience | Implemented |
| [HUB-008](#hub-008-accessibility) | Accessibility | User experience | Implemented |
| [HUB-009](#hub-009-local-formats) | Local formats | User experience | Implemented |
| [HUB-010](#hub-010-one-hub-with-a-landing-page) | One hub with a landing page | User experience | Agreed |
| [HUB-011](#hub-011-restricted-sign-in) | Restricted sign-in | Access and security | Agreed |
| [HUB-012](#hub-012-no-secrets-identity-based-access-to-azure) | No secrets, identity-based access to Azure | Access and security | Implemented |
| [HUB-013](#hub-013-reproducible-deployment) | Reproducible deployment | Azure and operations | Implemented |
| [HUB-014](#hub-014-presentation-theme-switch) | Presentation theme switch | User experience | Implemented |
| [HUB-015](#hub-015-azure-resource-group-names) | Azure resource group names | Azure and operations | Implemented |
| [HUB-016](#hub-016-processing-locations) | Processing locations | Azure and operations | Agreed |
| [HUB-017](#hub-017-cost-ceiling-and-idle-friendly-hosting) | Cost ceiling and idle-friendly hosting | Azure and operations | Implemented |
| [HUB-018](#hub-018-minimal-usage-data) | Minimal usage data | Data and privacy | Agreed |

[foundation]: https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/1#issuecomment-7987914638

## Data and privacy

### HUB-001: Synthetic data only

- **Requirement:** The hub uses fabricated data only. It contains none of the data listed under "Data that must never appear" in the hub profile, even if de-identified, and no content copied from production systems. Fixtures use fictional organisation names, never the real organisations listed in the profile.
- **Why:** Keeps the demos clear of personal data under the data protection law named in the hub profile, and lets presenters show them to any audience.
- **How we check:** Every fixture folder in `data/synthetic/` has a README that explains how its data was made. Pull request reviews check new fixtures.
- **Status:** Agreed
- **Enforced in:** `.github/copilot-instructions.md` (Non-negotiable rules), `.github/instructions/synthetic-data.instructions.md`

### HUB-002: Demo notice on every screen

- **Requirement:** Every demo screen shows a visible "Synthetic demo data" notice. The hub shows the demo disclaimer from the hub profile.
- **Why:** The audience must never mistake a demo for a real system or real data.
- **How we check:** Screenshots of every demo screen in each language show the notice.
- **Status:** Agreed
- **Enforced in:** `.github/instructions/frontend.instructions.md`

### HUB-018: Minimal usage data

- **Requirement:** The hub keeps no product analytics, saved interactions or stored documents and AI output beyond the open browser session. Application diagnostics contain only the aggregate counts, error categories and timings allowed in the [hub profile](hub-profile.md#operating-limits), never content, identity claims or user identifiers. The hub configures no additional log export or diagnostic destination. Azure's default platform and directory audit records, and resource log exports that a tenant policy attaches, are left as provided once the product owner has accepted their destination and retention.
- **Why:** The hub is a demonstration. Keeping less data reduces exposure and the need for retention rules, even though every input is synthetic.
- **How we check:** Review log statements and the deployment preview for diagnostic settings. After provisioning, and again after delayed policy actions, confirm that every diagnostic setting on hub resources is either absent or a policy-attached export the owner accepted. Run a presenter session and confirm that no content, claims or user identifiers appear in application output.
- **Status:** Agreed
- **Notes:** Provider-side retention, such as Document Intelligence's temporary result retention, is separate and stated in each use case plan. The owner accepted the demo tenant's mandatory AI resource log export on 24 December 2026 ([decision 0010](decisions/0010-retained-ai-access.md)).
- **Enforced in:** `.github/instructions/implementation.instructions.md`, `.github/instructions/infra.instructions.md`

## AI behaviour

### HUB-003: AI output is decision support

- **Requirement:** The hub presents AI output as decision support that a qualified person reviews. Generated content is labelled as AI-generated, names the reviewing role for the current perspective (one of the typical reviewing roles in the hub profile), and offers an explicit step to review, edit, accept, or reject it. AI output is never presented as one of the protected decisions listed in the hub profile.
- **Why:** The demos must be credible and safe for the audience, and each use case spec names what the AI must never decide.
- **How we check:** Every AI result on every screen has the label, the reviewer role, and the review step.
- **Status:** Agreed
- **Enforced in:** `.github/copilot-instructions.md` (Non-negotiable rules), `.github/instructions/frontend.instructions.md`

### HUB-004: Source-linked AI findings

- **Requirement:** Every AI finding links to the place in the input it is based on, such as a page, a field, or a passage. Missing information is shown as missing and never filled in by guessing.
- **Why:** Reviewers can only trust and check a finding they can trace. Every use case's acceptance criteria require this.
- **How we check:** In each demo, open the source of every finding for the synthetic cases, including the case where the AI must find nothing.
- **Status:** Agreed
- **Enforced in:** `.github/instructions/use-cases.instructions.md`, `.github/instructions/frontend.instructions.md`, `use-cases/_template.md` (Demo acceptance criteria)

## Languages and perspectives

### HUB-005: Supported languages

- **Requirement:** Every user-facing text is available in every supported language in the hub profile, and the presenter can switch the language at runtime. The profile's default language is used unless a use case spec says otherwise. AI prompts and output follow the selected language.
- **Why:** The audience works in these languages.
- **How we check:** Each screen switches language without losing the open case, and the AI output of at least one synthetic case is checked in the default language and one other supported language.
- **Status:** Agreed
- **Enforced in:** `.github/copilot-instructions.md`, `.github/instructions/frontend.instructions.md`, `.github/instructions/implementation.instructions.md`

### HUB-006: Visible perspective

- **Requirement:** Every demo screen shows which perspective from the hub profile is active, with a label, an icon, and the perspective colour, never colour alone. A use case that supports more than one perspective has a switch that keeps the open case and language. AI prompts and output follow the selected perspective.
- **Why:** The perspectives are different sides of the same processes, and the audience must always know whose work the screen shows.
- **How we check:** Screenshots of each screen show the indicator. For use cases with more than one perspective, switching changes the content and the reviewer role together.
- **Status:** Agreed
- **Enforced in:** `.github/copilot-instructions.md`, `.github/instructions/frontend.instructions.md`, `.github/instructions/implementation.instructions.md`

## User experience

### HUB-007: Deliberately designed UI

- **Requirement:** The hub is optimized for laptop presentations, as set in the [hub profile](hub-profile.md#identity); mobile phones and tablets are out of scope. It looks deliberately designed, like a premium product website with the visual character set in the profile, not like a generic AI-generated UI. All screens use the shared design tokens and components, with no one-off colours, font sizes, or spacing.
- **Why:** The demos are shown to decision makers, and a polished experience makes the ideas credible.
- **How we check:** UI pull requests include screenshots in both themes and in the default language and one other supported language at a representative laptop width. Visual review checks layout at 1280 and 1440 CSS pixels and follows the `frontend-design` skill. Keyboard and browser-zoom accessibility remain required under HUB-008.
- **Status:** Implemented ([foundation verification][foundation])
- **Enforced in:** `.github/copilot-instructions.md`, `.github/instructions/frontend.instructions.md`, `.github/skills/frontend-design/SKILL.md`

### HUB-008: Accessibility

- **Requirement:** The hub meets WCAG 2.2 level AA. It uses calm layouts, readable type, sufficient contrast, and never shows status by colour alone.
- **Why:** The audience includes people with different abilities, and accessibility is part of a credible design.
- **How we check:** An automated accessibility check and a keyboard-only walk-through of each new screen.
- **Status:** Implemented ([foundation verification][foundation])
- **Enforced in:** `.github/instructions/frontend.instructions.md`

### HUB-009: Local formats

- **Requirement:** Dates, times, numbers, and currency follow the formats in the hub profile.
- **Why:** The demos must feel native to the audience.
- **How we check:** Screenshots of screens with dates, times, and amounts.
- **Status:** Implemented ([foundation verification][foundation])
- **Enforced in:** `.github/instructions/frontend.instructions.md`

### HUB-010: One hub with a landing page

- **Requirement:** All demos live in one shared hub frontend unless a demo needs a separate app. A landing page lists each available demo with the perspectives it supports.
- **Why:** Presenters move between demos in one session, and the audience should see the whole range at a glance.
- **How we check:** The landing page lists every Implemented use case with its perspectives and opens it.
- **Status:** Agreed
- **Enforced in:** `.github/instructions/frontend.instructions.md`, `src/frontends/README.md`

### HUB-014: Presentation theme switch

- **Requirement:** A presenter can switch the landing page and every demo between the standard Azure design and the postal theme defined in the [hub profile](hub-profile.md), instead of choosing light or dark mode. Switching changes appearance only, preserving the open case, language, perspective, drafts and review state. Both themes retain the demo notice and accessibility requirements.
- **Why:** Presenters can show the same workflow in a familiar postal setting without creating a second app or suggesting an official service.
- **How we check:** Toggle both ways by keyboard on the landing page and mid-review. Navigate between demos and confirm the theme follows. Compare screenshots and contrast in both themes, including a non-default language. Confirm no case state changes or AI reruns.
- **Status:** Implemented ([foundation verification][foundation])
- **Enforced in:** `.github/instructions/frontend.instructions.md`, `.github/skills/frontend-design/SKILL.md`

## Access and security

### HUB-011: Restricted sign-in

- **Requirement:** Only the people set under "Who may sign in" in the hub profile can open the hub and call its APIs. Everyone else is refused. There is no anonymous access and no shared account.
- **Why:** Demos show ideas that aren't meant for everyone, and they run on paid Azure resources.
- **How we check:** An account that is allowed can sign in. An account that isn't allowed, for example a personal account or one from another organisation, is refused. A request to the API without a valid sign-in is rejected.
- **Status:** Agreed
- **Notes:** How to implement it, for example the Microsoft Entra ID setup, is decided in a decision record during the hub foundation. That decision must check whether registering an app in the organisation's tenant needs internal approval.
- **Enforced in:** `.github/copilot-instructions.md` (Non-negotiable rules), `.github/instructions/implementation.instructions.md`

### HUB-012: No secrets, identity-based access to Azure

- **Requirement:** No keys, connection strings, or other secrets appear in code, configuration, or infrastructure parameters. Services authenticate to Azure with Microsoft Entra ID: managed identities in Azure and the developer's own sign-in locally. Local key-based authentication is disabled on services that support it.
- **Why:** Keys leak, especially from repositories.
- **How we check:** GitHub secret scanning, and a review of the Bicep files for disabled local authentication and role assignments.
- **Status:** Implemented ([verification and sign-off](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/1#issuecomment-7988430085))
- **Enforced in:** `.github/copilot-instructions.md`, `.github/instructions/implementation.instructions.md`, `.github/instructions/infra.instructions.md`

## Azure and operations

### HUB-013: Reproducible deployment

- **Requirement:** All Azure resources are defined as code and can be deployed to a new, empty environment from configuration alone. No Azure region or resource name is hard-coded. An approved AI-only trial must be isolated from the application and its sign-in infrastructure, and never enabled by default.
- **Why:** Anyone on the team must be able to stand up their own copy of the hub for a presentation or for development.
- **How we check:** A deployment into a new environment succeeds without manual steps in the Azure portal. Compare the normal and trial previews: only the latter selects trial resources and temporary access, with a budget in both. Check that teardown preserves the existing notification destination.
- **Status:** Implemented ([foundation verification][foundation], [trial isolation checks](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues/40))
- **Enforced in:** `.github/copilot-instructions.md`, `.github/instructions/infra.instructions.md`. Decisions: [0001](decisions/0001-bicep-and-azd-for-infrastructure.md), [0009](decisions/0009-isolated-ai-trial.md).

### HUB-015: Azure resource group names

- **Requirement:** Every Azure resource group created for this hub must begin with the exact lowercase prefix `rg-post-hub-` followed by a non-empty, environment-specific suffix. This applies to shared infrastructure and individual demos, including temporary environments.
- **Why:** Presenters and operators can identify groups belonging to this hub without relying on subscription details.
- **How we check:** Inspect every resource group in the deployment preview and after provisioning. `rg-post-hub-demo1` is valid for environment `demo1`; `rg-post-hub-`, `rg-demo1` and `RG-POST-HUB-demo1` are not. A second environment must produce distinct names with the same prefix.
- **Status:** Implemented ([foundation verification][foundation])
- **Enforced in:** `.github/copilot-instructions.md`, `.github/instructions/infra.instructions.md`

### HUB-016: Processing locations

- **Requirement:** Use the preferred Azure location in the [profile](hub-profile.md#identity) first for the app, documents and regional model inference. Any alternative location or wider processing boundary requires explicit product owner approval before use. No automatic geographic fallback.
- **Why:** The region of a resource alone does not establish where model inference runs.
- **How we check:** Compare the deployment preview and deployed resource locations, model versions and deployment types with the approved plan. An unapproved global deployment or alternate location must stop the deployment even when the account is in the preferred region.
- **Status:** Agreed
- **Notes:** A monitoring destination, such as a policy-attached log workspace, is not a processing location. HUB-018 covers its approval.
- **Enforced in:** `.github/copilot-instructions.md`, `.github/instructions/infra.instructions.md`. Decision: [0005](decisions/0005-region.md).

### HUB-017: Cost ceiling and idle-friendly hosting

- **Requirement:** The hub's recurring Azure cost stays below the monthly ceiling in the [hub profile](hub-profile.md#operating-limits). Every deployed environment has a budget notification that does not exceed that ceiling and reaches a destination the owner has confirmed. Hosting scales to zero when idle, and presenters warm it up before a session. A resource with a fixed or usage-independent cost, such as reserved capacity or a dedicated cluster, needs the owner's approval in the plan that introduces it.
- **Why:** The hub is a demonstration funded from a shared budget. Azure budgets only notify and do not stop spending, so the design itself must keep idle cost low.
- **How we check:** The deployment preview shows the budget and its recipients. The implementation plan lists each billed resource with its pricing basis. An idle environment shows zero replicas, and the first load after a warm-up is measured before presenting.
- **Status:** Implemented ([foundation verification][foundation])
- **Notes:** Budget notifications are alerts, not spending caps. Hosting follows [0004](decisions/0004-hosting.md).
- **Enforced in:** `.github/instructions/infra.instructions.md`. Decision: [0004](decisions/0004-hosting.md).
