# Frontends

Put each independently runnable frontend in its own folder here. Keep demo screens in the shared hub frontend unless they need a separate app. Link each use case spec to its implementation once it exists.

## Shared hub toolchain

From `src/frontends/hub` with Node.js 24 and the [backend prerequisites](../backends/README.md#shared-hub-toolchain):

```sh
npm ci --ignore-scripts --no-audit --no-fund
npm run generate
git ls-files --error-unmatch src/generated/api.ts
git diff --exit-code -- src/generated/api.ts
npm run lint
npm run typecheck
npm test
npm run build
```

Generation reads the packaged Python schemas locally. Commit the generated `src/generated/api.ts` with any contract change; never edit it by hand.

## Run and review the hub

The UI and `/api/catalog` share the [protected FastAPI host](../backends/README.md#local-sign-in). After the toolchain checks above, run that host from the repository root. Use the registered `localhost` address, not a separate Vite server.

For local editing, `npm run dev` in `src/frontends/hub` watches the source and rebuilds `dist/` **without opening a port**. Refresh the protected page after each successful build. You can restart the host while watching, but stop the watcher with Ctrl+C before running `npm run build` or the toolchain checks above.

Without an approved registration, use `npm test`. It exercises the catalog states, keyboard controls, accessibility, contrast, Swiss formats and the [shared synthetic review](../../data/synthetic/shared/README.md). The tests use both perspectives, both themes and all four languages. Neither the test harness nor the fixture is a demo route or an input to the release build.

See [visual review](../../docs/design-system.md#review) and the [combined host image](../../infra/README.md#combined-host-image).

## UC-004 import review

The [Service workspace](hub/src/pages/uc004/ImportReview.tsx) is part of the shared build. The [protected host](../backends/README.md#serving-content) serves `/demos/uc-004` only when the release manifest lists it. Until [verification and sign-off](../../docs/implementation/uc-004-import-clarification.md#verification), the page returns 404 and the catalog omits it. There is no runtime mock mode.

For an offline walkthrough, see the [synthetic captures](../../docs/design-system.md#uc-004-service-workspace). Run `npm test -- tests/uc004.test.tsx` from `src/frontends/hub` to exercise [cases A–G](../../data/synthetic/uc-004/README.md) with test-only responses. These checks do not call Azure.

1. In A, focus each reading to locate it on the original. The field name is a button: from the input, press Shift+Tab and Enter to enlarge that field. Both views have an original-language text alternative independent of the AI reading. Correct any errors and check each readable field, including both order references. Compare the fields. The arithmetic passes, but the declaration does not say whether CHF 40 covers one notebook or both.
2. Open a source link to enlarge the page. Press Esc to return. Compare the draft with the fixed template. Editing, accepting and rejecting the draft are local actions; none sends a message.
3. In E, accept the **simulated** previous draft, then correct the declaration to CHF 80. The old approval disappears and the late copy is discarded. After checking the other fields, compare this ambiguous label with B's explicit total.
