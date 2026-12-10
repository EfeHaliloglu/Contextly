# Contextly

Learn English in context. Short 5–10 question tests built from film scenes, everyday
conversations and grammar patterns. Every answer teaches something: a plain-English
explanation, an example and a word card. Words you miss go into your personal
**Lexicon** and come back with spaced repetition.

- Plan: [`Milestones.md`](Milestones.md) (the source of truth) and [`Contextly-RoadMap.md`](Contextly-RoadMap.md)
- Stack: FastAPI + SQLAlchemy (async) + Postgres · SvelteKit (Svelte 5, SPA) · one service, one origin

## Requirements

| Tool | Version |
| --- | --- |
| Python | 3.12+ |
| [uv](https://docs.astral.sh/uv/) | latest |
| Node.js | 22+ |
| [pnpm](https://pnpm.io/) | 12 (`npm i -g pnpm`) |
| Postgres 16 | Docker **or** the portable Windows script below |

## Quick start

```bash
make setup      # creates .env with fresh JWT secrets, installs backend + frontend
make dev        # Postgres + API on :8000 + UI on :5173
```

Open <http://localhost:5173>. Vite proxies `/api` to the API, so the browser only ever
talks to one origin (same as production, where FastAPI serves the built UI).

### Windows without make or Docker

```powershell
./scripts/dev.ps1 setup
./scripts/dev.ps1 dev       # starts a portable Postgres 16 in .local/ automatically
```

`scripts/local_postgres.py start|stop|status` downloads the official Postgres binaries
into `.local/` (git-ignored) on first use. Nothing is installed system-wide.

## Common tasks

| Task | make | PowerShell |
| --- | --- | --- |
| Run everything | `make dev` | `./scripts/dev.ps1 dev` |
| Tests | `make test` | `./scripts/dev.ps1 test` |
| Lint and type check | `make lint` | `./scripts/dev.ps1 lint` |
| Check question content | `make content-check` | `./scripts/dev.ps1 content-check` |
| Browser tests (axe, motion, JS budget) | `make e2e` | `./scripts/dev.ps1 e2e` |

API docs are at <http://localhost:8000/docs> in development only.

## Design system

The Signal design system lives in `frontend/src/lib` (tokens in `styles/tokens.css`,
components in `components/`). Open <http://localhost:5173/_lab> to see every component
in every state, in both themes, with the motion switch.

Browser tests (`make e2e`) build the SPA and serve it with the API on one origin,
<http://127.0.0.1:8100>, using a separate database (`<your database>_e2e`, created and
migrated for you; Postgres must be running). Locally they use your installed Chrome; CI
installs Playwright's Chromium. Screenshot tests are opt-in: `cd frontend && pnpm test:visual`
(baselines are per OS).

## Content

Questions live in `content/en/<level>/*.yaml`, dictionary entries in `content/en/words.yaml`.

```bash
cd backend
uv run contextly content check    # option rules + plain-English rules; CI runs this
uv run contextly content import   # load into Postgres; safe to run again
```

Rules worth knowing before you write a question:

- 5 options, exactly 1 correct, similar length; every wrong option has a `why_wrong`.
- Feedback is plain English: short sentences, common words, target phrases in "double quotes",
  grammar terms only with a gloss: `past perfect (had + past participle)`.
- Changing a test that is already imported? Raise its `version`.

## Configuration

All settings live in `.env` (never committed). `python scripts/generate_secrets.py` creates
it from `.env.example` and fills `JWT_ACCESS_SECRET` / `JWT_REFRESH_SECRET`; it never
overwrites an existing secret. The API refuses to start if a secret is missing or shorter
than 32 bytes.

## Security model (short)

- Login gives two JWTs in HttpOnly cookies: access (10 min, `Path=/api`) and refresh
  (`Path=/api/v1/auth`, ends 7 days after login, never extended). Each refresh token works
  once; a reused one logs out the whole chain.
- Every POST/PUT/PATCH/DELETE under `/api` must send our `Origin` and echo the `ctx_csrf`
  cookie in `X-CSRF-Token` (login/register: Origin only).
- 5 failed logins per IP + email in 15 minutes return 429. Errors always look like
  `{"error": {"code": "...", "message": "..."}}`.
- Strict CSP (own origin only; the SPA's inline bootstrap script is allowed by hash).

## Project layout

```text
backend/    FastAPI app (app/), tests, Alembic migrations
frontend/   SvelteKit SPA
content/en/ Questions as YAML (checked in CI, imported into Postgres)
scripts/    secrets, dev runner, portable Postgres
```

## Git hooks

```bash
uv run --project backend pre-commit install     # from the repo root
```

Runs ruff, ruff-format and gitleaks on every commit.
