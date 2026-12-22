# 0003: React and TypeScript frontend with a Python API

**Status:** Accepted

**Date:** 2026-12-22

**Related:** [HUB-004 to HUB-010 and HUB-014](../hub-requirements.md#overview), [first five use cases](../../use-cases/README.md)

## Context

The five drafts need interactive evidence views, replay controls and a consistent review experience in four languages. Some require numerical analysis and others use document or speech services. None needs a public, search-indexed website.

## Options considered

| Option | Advantages | Disadvantages |
| --- | --- | --- |
| React, TypeScript and Vite with FastAPI in Python | Typed interactive views and direct use of Python forecasting and evaluation tools. | Two toolchains and a contract to keep aligned. |
| TypeScript for both frontend and backend | One language and shared types. | Python-based analysis may later need a separate service. |
| Python dashboard framework | Short path to a single chart or model prototype. | Less control over shared navigation, document overlays and keyboard review. |

## Decision

Use a single React application under `src/frontends/` and a FastAPI application under `src/backends/`, with separate modules for each demo. Generate frontend API types from the backend's OpenAPI contract to keep the two aligned.

## Consequences

- Keep review state in the current browser session. The server checks constraints against synthetic source data, not client-provided conclusions. Don't introduce a shared database until a use case needs it.
- Keep credentials and model calls on the server. Pass the selected language and perspective explicitly. Separate model output from calculated values and source references.
- Pin versions and record verified build, test and run commands when the foundation is implemented, not at proposal time.
- Microsoft Learn checked 22 December 2026: [containerised web API hosting](https://learn.microsoft.com/en-us/azure/container-apps/tutorial-code-to-cloud) and [structured responses with Python](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/structured-outputs?view=foundry). Neither dictates the frontend framework.
