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
