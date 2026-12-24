# Hub design system

The shared landing page is a **showcase** surface for presenters and the hub's technical and business audience. It explains one idea—AI proposes; a qualified person decides—and directs visitors to the verified demo catalog. UI values and visual character follow the [hub profile](hub-profile.md), [HUB-007, HUB-008 and HUB-014](hub-requirements.md#overview), and the [frontend design reference](../.github/skills/frontend-design/reference.md).

## Themes and tokens

The single source of design values is [`tokens.css`](../src/frontends/hub/src/styles/tokens.css). Components consume semantic custom properties rather than defining screen-specific colors, type sizes or spacing.

| Token group | Use |
| --- | --- |
| Type | Segoe UI/Segoe UI Variable with bundled Microsoft Selawik fallback; showcase and workspace title, body and meta scales; regular and semibold weights. |
| Space and measure | 4 px base rhythm, fluid section padding and gutters, and text/content/wide maximum widths. |
| Shape and elevation | 8 px controls, 16 px panels, 28 px showcase tiles, pill actions; shadows reserved for floating overlays. |
| Motion | 120 ms feedback, 240 ms state changes, 600 ms entrance; reduced-motion preference collapses motion. |
| Identity and perspective | Swiss-red hub signature and theme-independent operations/service accents; accents identify perspective, never actions or status. |
| Status | Success, warning and danger are always paired with readable text or an icon. |

The **Azure** theme is the default. It uses Azure blue for actions and focus, cool neutral surfaces and a translucent navigation bar. The **postal** presentation mode uses original yellow surfaces, dark text and a clear yellow navigation bar; it uses no third-party logo or copied brand asset. Both themes retain the same content, permissions and API behavior.

### Text contrast

The token test calculates WCAG contrast ratios from `tokens.css`. It checks primary, secondary, tertiary and action text on the surface, soft surface and brand surface in both themes, plus primary-button, inverse-footer, perspective-label and selected-perspective text. Each text pairing meets the 4.5:1 AA threshold; focus indicators are checked against each theme surface at 3:1 or better.

| Theme and pairing | Contrast |
| --- | ---: |
| Azure primary text `#14181f` on white | 17.79:1 |
| Azure secondary text `#5b6472` on white | 5.98:1 |
| Azure tertiary text `#686f7b` on soft surface `#f5f6f8` | 4.68:1 |
| Azure action text `#0067b8` on soft surface `#f5f6f8` | 5.35:1 |
| Azure white button text on `#0078d4` | 4.53:1 |
| Postal primary text `#1a1a1a` on soft yellow `#fff6cc` | 16.00:1 |
| Postal secondary text `#4a4a46` on brand yellow `#ffd000` | 6.05:1 |
| Postal tertiary text `#5a5a55` on brand yellow `#ffd000` | 4.71:1 |
| Postal white button text on dark action `#1a1a1a` | 17.40:1 |
| Operations accent `#00695c` on its tint `#eef6f4` | 6.02:1 |
| Service accent `#5c2d91` on its tint `#f5f1fa` | 8.42:1 |

The Azure tertiary token is slightly darker than the starter reference value so it also reaches AA on the soft surface.

## Shared components

| Component | Contract |
| --- | --- |
| `Shell` | Persistent header, synthetic-data notice, optional demo perspective, keyboard skip link, language and theme controls, and footer with the disclaimer and sign-out. |
| `LanguageSwitcher` | German, French, Italian and English buttons with an announced group name and `aria-pressed` state. Each accessible name starts with the visible code and includes the full language name, e.g. `FR Français`. The selected language updates page text, document language and title. |
| `ThemeSwitch` | Azure and postal buttons with an announced group name and `aria-pressed` state. It changes semantic tokens only and does not reload the catalog. |
| `CatalogSection` | Explicit loading, empty, ready, error and signed-out states. Released demos show their supported perspectives with labels and icons, not color alone. |
| `PerspectiveTag` | Uses the profile's operations or service accent and localized label. |
| `PerspectiveControl` | Shows one perspective as a labelled icon indicator, or offers an accessible switch when several are supported. |
| `ReviewPanel` | Presents loading, error, missing, draft and reviewed states. A draft requires at least one source link and offers explicit accept, edit and reject actions. It names the reviewing role. |

The app's providers wrap all pages. Language and theme preferences use `sessionStorage` only and remain for the open browser session. They do not change access, case data or backend behavior. Formatting uses Swiss dates (`dd.mm.yyyy`), 24-hour time in `Europe/Zurich`, locale-sensitive numbers and CHF.

### Sign-out

Submitting the footer form unmounts the open page. The shared shell keeps the notice and focuses a single link back to the protected home page. This is a local prompt to sign in again, not a new route or confirmation of server-side logout. The [host](../src/backends/README.md#serving-content) handles the session and the hosted redirect.

Keyboard captures with a simulated local session: German at 1280 px ([Azure](assets/shell-review/de-azure-sign-out-1280.png), [postal](assets/shell-review/de-postal-sign-out-1280.png)) and French at 1440 px ([Azure](assets/shell-review/fr-azure-sign-out-1440.png), [postal](assets/shell-review/fr-postal-sign-out-1440.png)).

### Perspective and review component captures

Pass a `perspective` selection to [`Shell`](../src/frontends/hub/src/components/Shell.tsx) on demo pages. Supply `value` and the page's `perspectives`; add `onChange` for multiple perspectives. The shell places one `PerspectiveControl` before the language buttons and colours the header rule. Do not add another navigation bar. Shared pages omit the selection. Signing out removes it along with the open view. At high zoom the header scrolls with the page to avoid covering the workspace.

Synthetic header previews with keyboard focus on the theme switch:

| Perspective | German, 1280 px | French, 1440 px |
| --- | --- | --- |
| Service | [Azure](assets/shell-review/de-azure-service-header-1280.png) · [Postal](assets/shell-review/de-postal-service-header-1280.png) | [Azure](assets/shell-review/fr-azure-service-header-1440.png) · [Postal](assets/shell-review/fr-postal-service-header-1440.png) |
| Operations | [Azure](assets/shell-review/de-azure-operations-header-1280.png) · [Postal](assets/shell-review/de-postal-operations-header-1280.png) | [Azure](assets/shell-review/fr-azure-operations-header-1440.png) · [Postal](assets/shell-review/fr-postal-operations-header-1440.png) |

These captures show a synthetic component preview, not a released use case. Each 1280 px screenshot combines the selected perspective, its reviewing role, a source-linked draft, theme and language. The additional 1440 px capture provides a second laptop-width check.

| Language and selected perspective | Azure, 1280 px | Postal, 1280 px |
| --- | --- | --- |
| German, Operations | [Screenshot](assets/review-components/de-azure-operations-1280.png) | [Screenshot](assets/review-components/de-postal-operations-1280.png) |
| German, Service | [Screenshot](assets/review-components/de-azure-service-1280.png) | [Screenshot](assets/review-components/de-postal-service-1280.png) |
| French, Operations | [Screenshot](assets/review-components/fr-azure-operations-1280.png) | [Screenshot](assets/review-components/fr-postal-operations-1280.png) |
| French, Service | [Screenshot](assets/review-components/fr-azure-service-1280.png) | [Screenshot](assets/review-components/fr-postal-service-1280.png) |

Additional laptop-width capture: [German, postal theme, Service at 1440 px](assets/review-components/de-postal-service-1440.png).

### Swiss formats during review

The [shared synthetic example](../data/synthetic/shared/README.md) shows the same transfer time and invoice total in both perspectives. The focused source link points to the transfer time for Operations and the amount for Service. These are isolated component captures, not catalog entries.

| Language and perspective | Azure | Postal |
| --- | --- | --- |
| German, Operations | [1280 px](assets/review-components/de-azure-formats-1280.png) | [1280 px](assets/review-components/de-postal-formats-1280.png) |
| French, Service | [1440 px](assets/review-components/fr-azure-formats-1440.png) | [1440 px](assets/review-components/fr-postal-formats-1440.png) |

### UC-004 Service workspace

The [import review](../src/frontends/README.md#uc-004-import-review) places the two original pages and their editable readings beside the rule comparison and `ReviewPanel`. Outlines sit outside the printed text. Source links open a larger view of the same region. Changing the interface language keeps the original German declaration and French invoice.

These are offline Chromium captures of the compiled app with synthetic document and wording responses, not live Azure output. The example misread order references are invented. The pages in these captures still print the earlier order reference `O1`, now `K4`; the layout is unchanged.

| Case A | Azure | Postal |
| --- | --- | --- |
| German, 1280 px | [Review](assets/uc-004-review/de-azure-service-1280.png) | [Review](assets/uc-004-review/de-postal-service-1280.png) |
| French, 1440 px | [Review](assets/uc-004-review/fr-azure-service-1440.png) | [Review](assets/uc-004-review/fr-postal-service-1440.png) |

The same question in [Italian](assets/uc-004-review/it-postal-service-1280.png) and [English](assets/uc-004-review/en-postal-service-1280.png). Compare E's [simulated misreading](assets/uc-004-review/de-postal-replay-1280.png) with the [corrected amount and discarded reply](assets/uc-004-review/de-postal-corrected-1280.png). In [G](assets/uc-004-review/fr-postal-arithmetic-1440.png), the printed and calculated totals disagree, so there is no question.

## Add a released demo

Only add an entry to the protected release catalog after its use case is implemented and verified. Keep its stable ID, translated `titleKey`, same-origin route and supported perspective IDs in the API contract. Add the title for that key to the `demos` map in all four language resources. The catalog intentionally shows the key if a translation is missing; tests check locale structure and the fallback. Never put demo fixtures in the release catalog or frontend source.

## Review

From `src/frontends/hub`, run `npm run lint`, `npm run typecheck`, `npm test` and `npm run build`. Tests cover the translated shell, keyboard switching without refetch, catalog states, Swiss formatting, language-key parity, automated accessibility rules and token contrast. The automated accessibility scan runs in jsdom without CSS, so its color-contrast rule is excluded; the separate token test calculates the actual theme color pairs.

For visual review, inspect both themes in German and another supported language at 1280 px, then confirm the layout at 1440 px. Check keyboard focus, the complete hero and catalog states, long labels and reduced motion. Keep WCAG 2.2 AA and browser zoom/reflow support; mobile and tablet widths are not release criteria. The 390 px captures below are historical supplementary evidence from the initial shell review, not a supported target. The frontend is a static build; the protected backend serves the compiled assets and `/api/catalog`. See the [frontend run instructions](../src/frontends/README.md#run-and-review-the-hub).

### Landing-page review captures

The home link's accessible name includes both lines of brand text before the localised home destination, even when browser zoom leaves only the mark visible. The 1280 px header captures show keyboard focus on the selected theme: German [Azure](assets/shell-review/de-azure-header-1280.png) and [postal](assets/shell-review/de-postal-header-1280.png), French [Azure](assets/shell-review/fr-azure-header-1280.png) and [postal](assets/shell-review/fr-postal-header-1280.png).

These full-page captures use a synthetic empty-catalog response. The landing page is shared, so it has no active perspective; the ready-catalog test verifies both perspective labels.

| Language and theme | 1440 px laptop capture | Historical 390 px capture (not supported target) |
| --- | --- | --- |
| German, Azure | ![German Azure theme at 1440 px](assets/shell-review/de-azure-1440.png) | ![German Azure theme at 390 px](assets/shell-review/de-azure-390.png) |
| German, postal | ![German postal theme at 1440 px](assets/shell-review/de-postal-1440.png) | ![German postal theme at 390 px](assets/shell-review/de-postal-390.png) |
| French, Azure | ![French Azure theme at 1440 px](assets/shell-review/fr-azure-1440.png) | ![French Azure theme at 390 px](assets/shell-review/fr-azure-390.png) |
| French, postal | ![French postal theme at 1440 px](assets/shell-review/fr-postal-1440.png) | ![French postal theme at 390 px](assets/shell-review/fr-postal-390.png) |
