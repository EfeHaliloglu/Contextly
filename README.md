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

`make dev` also migrates the database and imports the questions, so the app is ready to
use. Open <http://localhost:5173>. Vite proxies `/api` to the API, so the browser only ever
talks to one origin (same as production, where FastAPI serves the built UI).

### Windows without make or Docker

```powershell
./scripts/dev.ps1 setup
./scripts/dev.ps1 dev       # starts a portable Postgres 16 in .local/ automatically
```

`scripts/local_postgres.py start|stop|status` downloads the official Postgres binaries
into `.local/` (git-ignored) on first use. Nothing is installed system-wide.

Windows notes:

- Use PowerShell 5.1 or 7. If scripts are blocked, run once:
  `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
- Port 5432 already taken (another Postgres)? Stop it, or change the port in `DATABASE_URL`
  and `TEST_DATABASE_URL`.
- Browser tests use your installed Chrome (`channel: 'chrome'`). Without Chrome, run
  `pnpm exec playwright install chromium` in `frontend/` and set `CI=1`.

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

## Adding content

Each test is one YAML file in `content/en/<level>/` (5–10 questions; A1 and A2 have 12 tests
and 100 questions each: ten tests of 8 and two of 10; B1, B2 and C1 have 16 tests and 140 questions: ten of 8 and six of 10). Dictionary entries live in `content/en/words.yaml`; every question links
at least one of them, and those are the words that go to the learner's Lexicon.

```yaml
slug: a1-at-home            # unique; the URL is /test/<slug>
lang: en
level: A1                   # A1 A2 B1 B2 C1
version: 1                  # raise it whenever you change an imported test
title: At Home
theme: Home and family
description: Rooms, family and the small jobs of the day.
questions:
  - key: q1                 # unique inside the file, never reused
    kind: daily             # scene | daily | grammar | vocab | idiom | error_hunt
    context:
      - { speaker: A, line: "Do you have any brothers or sisters?" }
      - { speaker: B, line: "Yes, ___ two sisters." }
    options:
      - { text: "I have", correct: true }
      - { text: "I has", why_wrong: "\"Has\" is for he, she and it. With \"I\", we say \"have\"." }
      # ... 5 options in all
    explanation: "We use \"I have\" to talk about the people in our family."
    words: [sister]          # slugs from words.yaml
```

Question kinds: `scene` (a film-like scene description plus a line with one `___`),
`daily` (a dialogue of two or more lines, one `___`), `grammar` (one sentence, one `___`),
`idiom` (one `___`), `vocab` (no blank; a `prompt` like *What does "tiny" mean here?*) and
`error_hunt` (B1 and up; no blank; every option is a piece of the sentence, the correct one
is the mistake).

Then check and load it:

```bash
cd backend
uv run contextly content check    # every rule below; CI runs this and fails on errors
uv run contextly content import   # loads into Postgres; safe to run again
uv run pytest tests/content       # the bank tests (counts, kind mix, placement pool)
```

The importer refuses a changed test whose `version` did not go up, so learners' saved
attempts never point at questions that changed under them.

### Option rules (R)

| Rule | What it checks |
| --- | --- |
| R1 | exactly 5 options, exactly 1 correct |
| R2 | no two options are the same |
| R3 | similar length: the longest option is at most 1.5× the shortest, word counts differ by 1 at most |
| R4 | across the bank, "the correct one is the only longest" and "the only shortest" stay under 25% each |
| R5 | no "all of the above" / "none of the above" |
| R6 | every wrong option has a `why_wrong`; the correct one has none |
| R7 | 5–10 questions, unique slugs and keys, every question links known words |
| K1 | the question has the shape its `kind` needs (see above) |

### Plain-English rules (P)

All learner-facing text (explanations, `why_wrong`, definitions, examples) is checked.
Explain like you would to a friend whose English is B1 or lower.

| Rule | What it checks |
| --- | --- |
| P1 | readability: Flesch-Kincaid grade ≤ 5 for A1–A2 tests, ≤ 7 above |
| P2 | sentences of 20 words at most, 14 on average |
| P3 | common words only (word frequency Zipf ≥ 4.0 for A1–A2, ≥ 3.5 above) |
| P4 | grammar terms come with a short gloss: `past perfect (had + past participle)` |
| P5 | an explanation has 3 sentences at most |
| P6 | warning for "just", "simply", "clearly", "obviously", "of course", "everyone knows" and "!" (they can make learners feel bad) |

Tips: words in "double quotes" are the language being taught, so P3 skips them; put rare
words and names there, or choose a more common word. Use "B" or "he or she" instead of
names with an apostrophe ("Sam's"). For A1–A2, keep every feedback word very common.

## Configuration

All settings live in `.env` (never committed). `python scripts/generate_secrets.py` creates
it from `.env.example` and fills `JWT_ACCESS_SECRET` / `JWT_REFRESH_SECRET`; it never
overwrites an existing secret. The API refuses to start if a secret is missing or shorter
than 32 bytes.

| Variable | Default | Meaning |
| --- | --- | --- |
| `APP_ENV` | `development` | `development`, `test` or `production` (`/docs` is only on in development) |
| `APP_ORIGIN` | `http://localhost:5173` | the one origin the browser uses; requests from others are refused |
| `DATABASE_URL` | local Postgres | `postgresql+asyncpg://…`; a Neon or Supabase URL in production |
| `TEST_DATABASE_URL` | local `contextly_test` | used by `pytest` only |
| `JWT_ACCESS_SECRET`, `JWT_REFRESH_SECRET` | generated | 32+ random bytes each, different from each other |
| `JWT_ALGORITHM`, `JWT_ISSUER`, `JWT_AUDIENCE` | `HS256`, `contextly`, `contextly-web` | token settings |
| `ACCESS_TOKEN_MINUTES` | `10` | access token life |
| `REFRESH_TOKEN_DAYS` | `7` | how long a login lasts at most |
| `COOKIE_SECURE` | `false` | set `true` behind HTTPS |

## Quality checks

| Check | Command | In CI |
| --- | --- | --- |
| Backend tests, ruff, mypy | `make test`, `make lint` | yes |
| Content rules | `make content-check` | yes |
| Frontend unit tests, svelte-check | `cd frontend && pnpm test && pnpm check` | yes |
| Browser tests: journeys, axe in both themes, keyboard, 200% zoom, motion, JS budget (≤ 160 KB gzip) | `make e2e` | yes |
| Screenshots: the lab and the main screens, 2 themes × 375 / 1440 px | `cd frontend && pnpm test:visual` | no (per OS) |
| Lighthouse on every main screen, phone and desktop | see below | no |

Lighthouse: build, start the one-origin server, then run the script (it signs up a
throwaway learner in its own Chrome profile):

```bash
cd frontend && pnpm build
uv run --project ../backend python ../scripts/e2e_server.py     # leave it running
node scripts/lighthouse.mjs                                    # in a second terminal
```

Restart the server after each build (it reads the built files at start).

## Deploy (one container)

The `Dockerfile` builds the UI, puts it next to the API and starts one server on `$PORT`
(8000 by default). On every start it runs the migrations and imports the questions; both
are safe to repeat.

```bash
docker build -t contextly .
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql+asyncpg://USER:PASSWORD@HOST/DB \
  -e APP_ORIGIN=https://your.domain \
  -e JWT_ACCESS_SECRET=... -e JWT_REFRESH_SECRET=... \
  contextly
python scripts/smoke.py https://your.domain   # health, page, sign-up, one finished test
```

The image sets `APP_ENV=production` (no `/docs`) and `COOKIE_SECURE=true`, so serve it
over HTTPS. Any host that runs a container works (for example a Render web service with a
Neon or Supabase Postgres). CI builds the image and runs the smoke test against it.
`DATABASE_URL` can be pasted as the host gives it (`postgresql://…?sslmode=require`);
the app turns it into the asyncpg form.

Render: Dashboard → New → Blueprint → this repository. `render.yaml` creates the service
and the JWT secrets; paste only `DATABASE_URL`. The app uses the service's own
`https://….onrender.com` address as `APP_ORIGIN` unless you set one. On the free plan the
service sleeps after 15 idle minutes, so the first visit after that takes about a minute.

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
scripts/    secrets, dev runner, portable Postgres, e2e server, smoke test
```

## Git hooks

```bash
uv run --project backend pre-commit install     # from the repo root
```

Runs ruff, ruff-format and gitleaks on every commit.
