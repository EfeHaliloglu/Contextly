# syntax=docker/dockerfile:1
# One service, one origin: the SvelteKit build is served by FastAPI next to the API.
#   docker build -t contextly .
#   docker run -p 8000:8000 --env-file .env.production contextly
# Needs DATABASE_URL, APP_ORIGIN, JWT_ACCESS_SECRET and JWT_REFRESH_SECRET; see README.

# 1. The frontend build
FROM node:24-slim AS web
WORKDIR /src/frontend
ENV COREPACK_ENABLE_DOWNLOAD_PROMPT=0
RUN corepack enable
COPY frontend/package.json frontend/pnpm-lock.yaml frontend/pnpm-workspace.yaml ./
RUN pnpm install --frozen-lockfile
COPY frontend/ ./
RUN pnpm build

# 2. The API, with the build and the content next to it (same layout as the repo)
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.12 /uv /usr/local/bin/uv
ENV PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/app/.venv \
    PATH=/app/.venv/bin:$PATH
WORKDIR /app/backend
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --locked --no-dev --group content --no-install-project
COPY backend/alembic.ini ./
COPY backend/alembic/ ./alembic/
COPY backend/app/ ./app/
RUN uv sync --locked --no-dev --group content
COPY content/ /app/content/
COPY --from=web /src/frontend/build /app/frontend/build
COPY scripts/docker-start.sh /app/start.sh

RUN useradd --create-home --uid 10001 contextly && chmod +x /app/start.sh
USER contextly
ENV APP_ENV=production \
    COOKIE_SECURE=true \
    PORT=8000
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s \
    CMD python -c "import os,urllib.request;urllib.request.urlopen(f'http://127.0.0.1:{os.environ[\"PORT\"]}/api/v1/health',timeout=4)"
CMD ["/app/start.sh"]
