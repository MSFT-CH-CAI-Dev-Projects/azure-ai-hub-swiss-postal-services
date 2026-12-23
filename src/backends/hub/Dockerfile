FROM node:24.21.0-bookworm-slim AS frontend
WORKDIR /ui
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --ignore-scripts --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM ghcr.io/astral-sh/uv:0.12.22 AS uv
FROM python:3.12-slim AS builder
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
COPY src/ src/
RUN uv sync --locked --no-dev --no-editable --no-cache

FROM python:3.12-slim
WORKDIR /app
COPY --from=builder /app/.venv .venv
COPY --from=frontend /ui/dist ./frontend
COPY uc004_inputs/ ./data/synthetic/uc-004/inputs/
ENV HUB_FRONTEND_DIR=/app/frontend
USER 10001:10001
EXPOSE 8000
ENTRYPOINT ["/app/.venv/bin/uvicorn", "postal_hub.host:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000", "--no-access-log", "--no-proxy-headers"]
