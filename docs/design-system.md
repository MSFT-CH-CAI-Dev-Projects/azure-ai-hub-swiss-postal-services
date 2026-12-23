# Hub design system

The shared landing page is a **showcase** surface for presenters and the hub's technical and business audience. It explains one idea—AI proposes; a qualified person decides—and directs visitors to the verified demo catalog. UI values and visual character follow the [hub profile](hub-profile.md), [HUB-007, HUB-008 and HUB-014](hub-requirements.md#overview), and the [frontend design reference](../.github/skills/frontend-design/reference.md).

## Themes and tokens

The single source of design values is [`tokens.css`](../src/frontends/hub/src/styles/tokens.css). Components consume semantic custom properties rather than defining screen-specific colors, type sizes or spacing.

| Token group | Use |
| --- | --- |
| Type | Segoe UI/Segoe UI Variable with bundled Microsoft Selawik fallback; display, title, body and small scales; regular and semibold weights. |
| Space and measure | 4 px base rhythm, fluid section padding and gutters, and text/content/wide maximum widths. |
| Shape and elevation | 8 px controls, 16 px panels, 28 px showcase tiles, pill actions; shadows reserved for floating overlays. |
| Motion | 120 ms feedback, 240 ms state changes, 600 ms entrance; reduced-motion preference collapses motion. |
| Identity and perspective | Swiss-red hub signature and theme-independent operations/service accents; accents identify perspective, never actions or status. |
| Status | Success, warning and danger are always paired with readable text or an icon. |

The **Azure** theme is the default. It uses Azure blue for actions and focus, cool neutral surfaces and a translucent navigation bar. The **postal** presentation mode uses original yellow surfaces, dark text and a clear yellow navigation bar; it uses no third-party logo or copied brand asset. Both themes retain the same content, permissions and API behavior.

### Text contrast

The token test calculates WCAG contrast ratios from `tokens.css`. It checks primary, secondary, tertiary and action text on the surface, soft surface and brand surface in both themes, plus primary-button, inverse-footer and perspective-label text. Each text pairing meets the 4.5:1 AA threshold; focus indicators are checked against each theme surface at 3:1 or better.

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
| `Shell` | Persistent header, synthetic-data notice, keyboard skip link, language and theme controls, and footer with the disclaimer and sign-out. |
| `LanguageSwitcher` | German, French, Italian and English buttons with an announced group name and `aria-pressed` state. The selected language updates page text, document language and title. |
| `ThemeSwitch` | Azure and postal buttons with an announced group name and `aria-pressed` state. It changes semantic tokens only and does not reload the catalog. |
| `CatalogSection` | Explicit loading, empty, ready, error and signed-out states. Released demos show their supported perspectives with labels and icons, not color alone. |
| `PerspectiveTag` | Uses the profile's operations or service accent and localized label. |

The app's providers wrap all pages. Language and theme preferences use `sessionStorage` only and remain for the open browser session. They do not change access, case data or backend behavior. Formatting uses Swiss dates (`dd.mm.yyyy`), 24-hour time in `Europe/Zurich`, locale-sensitive numbers and CHF.

## Add a released demo

Only add an entry to the protected release catalog after its use case is implemented and verified. Keep its stable ID, translated `titleKey`, same-origin route and supported perspective IDs in the API contract. Add the title for that key to the `demos` map in all four language resources. The catalog intentionally shows the key if a translation is missing; tests check locale structure and the fallback. Never put demo fixtures in the release catalog or frontend source.

## Review

From `src/frontends/hub`, run `npm run lint`, `npm run typecheck`, `npm test` and `npm run build`. Tests cover the translated shell, keyboard switching without refetch, catalog states, Swiss formatting, language-key parity, automated accessibility rules and token contrast. The automated accessibility scan runs in jsdom without CSS, so its color-contrast rule is excluded; the separate token test calculates the actual theme color pairs.

For visual review, inspect both themes at 1440 px and 390 px, starting in German and checking another supported language. Check keyboard focus, the complete hero and catalog states, long labels and reduced motion. The frontend is a static build; the protected backend serves the compiled assets and `/api/catalog`. See the [frontend run instructions](../src/frontends/README.md#run-and-review-the-hub).

### Landing-page review captures

These full-page captures use a synthetic empty-catalog response. The landing page is shared, so it has no active perspective; the ready-catalog test verifies both perspective labels.

| Language and theme | 1440 px | 390 px |
| --- | --- | --- |
| German, Azure | ![German Azure theme at 1440 px](assets/shell-review/de-azure-1440.png) | ![German Azure theme at 390 px](assets/shell-review/de-azure-390.png) |
| German, postal | ![German postal theme at 1440 px](assets/shell-review/de-postal-1440.png) | ![German postal theme at 390 px](assets/shell-review/de-postal-390.png) |
| French, Azure | ![French Azure theme at 1440 px](assets/shell-review/fr-azure-1440.png) | ![French Azure theme at 390 px](assets/shell-review/fr-azure-390.png) |
| French, postal | ![French postal theme at 1440 px](assets/shell-review/fr-postal-1440.png) | ![French postal theme at 390 px](assets/shell-review/fr-postal-390.png) |
