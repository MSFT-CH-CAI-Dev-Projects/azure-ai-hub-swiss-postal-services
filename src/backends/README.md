# Backends

Put each independently runnable API, worker, or service in its own folder here. Keep Azure AI integration code with the service that uses it. Link each use case spec to its implementation once it exists.

## Shared hub toolchain

From `src/backends/hub` with Python 3.12 and uv 0.12.22:

```sh
uv sync --locked
uv run --locked ruff format --check .
uv run --locked ruff check .
uv run --locked mypy src tests
uv run --locked pytest -q
uv build --wheel
```

The wheel contains the shared catalog models and an offline OpenAPI exporter. No server or anonymous test route is provided. Run the [frontend checks](../frontends/README.md#shared-hub-toolchain) after changing the models. Repository checks also compare the catalog, bilingual workshop references and perspective translations with the profile.
