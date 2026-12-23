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

From `src/frontends/hub`:

```sh
npm ci --ignore-scripts --no-audit --no-fund
npm run dev -- --host 127.0.0.1
```

The Vite server renders the landing page without Azure sign-in. Without the protected backend, the catalog shows its connection-error state; it does not supply or release demo entries. `npm test` exercises the loading, empty, ready, error, and signed-out catalog states, perspective controls, source-linked review states and actions with in-memory synthetic data. It also checks language/theme switching, formatting, accessibility semantics, and token contrast. These fixtures are test-only and are never included in the application build.

The production build is a static frontend bundle. The protected backend serves it and owns `/api/catalog`; run the complete application through the documented backend and deployment workflow when checking sign-in and released routes.
