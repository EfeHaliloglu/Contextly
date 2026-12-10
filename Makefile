# Contextly tasks. On Windows without make, use: ./scripts/dev.ps1 <target>
.PHONY: setup dev db db-stop test test-backend test-frontend lint format content-check content-import e2e

setup:            ## install dependencies and create .env
	python scripts/generate_secrets.py
	cd backend && uv sync
	cd frontend && pnpm install

dev:              ## database + API (:8000) + UI (:5173)
	python scripts/dev.py

db:               ## start Postgres (docker compose)
	docker compose up -d --wait db

db-stop:
	docker compose down

test: test-backend test-frontend

test-backend:
	cd backend && uv run pytest

test-frontend:
	cd frontend && pnpm test

lint:
	cd backend && uv run ruff check . && uv run ruff format --check . && uv run mypy app
	cd frontend && pnpm check

format:
	cd backend && uv run ruff check --fix . && uv run ruff format .

content-check:
	cd backend && uv run contextly content check

content-import:
	cd backend && uv run contextly content import

e2e:
	cd frontend && pnpm test:e2e
