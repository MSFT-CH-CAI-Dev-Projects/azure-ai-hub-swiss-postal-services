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

Generation reads the packaged Python schemas locally. Commit the generated `src/generated/api.ts` with any contract change; never edit it by hand. The build currently bundles the catalog contract as a Vite library. The tests compile valid and deliberately invalid TypeScript consumers. This package does not yet serve a UI.
