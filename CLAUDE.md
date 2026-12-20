# CLAUDE.md — Ancient Atlas

## What this project is

Ancient Atlas is a searchable atlas of ancient and medieval buildings (Roman, Romanesque, Gothic).
The app is deliberately simple. **The real goal is the engineering around it**: I am running it
"like a real company" to build a Cloud / DevOps → Platform Engineer portfolio.

I am learning as I go (studying for AWS Solutions Architect Associate). Optimise for my
understanding, not just working code.

## Current status

- **Phase:** 1 — Containerise (local only, no AWS yet)
- **Step:** API alone. All home and detail page endpoints work locally with fake data
  (`api/repositories/`), 78 tests passing. `db/schema.sql` is written but never run yet.
- **Next:** Dockerfile for the API, then add Postgres to Compose and replace the fake data with SQL.

## Stack

| Part | Choice |
|---|---|
| Frontend | React + Vite, built and served by nginx |
| API | Python 3.12, FastAPI, Uvicorn |
| Database | PostgreSQL 16 (container locally, Amazon RDS later) |
| Local run | One `docker-compose.yml` |
| Later | Terraform, Amazon ECS (Fargate), RDS, ALB, GitHub Actions, Prometheus + Grafana |

## Features

**Phase 1 (build now):**
- **Browse:** home page of building cards (photo, name, place, century, style)
- **Search and filter:** search by name; filter by style, country, century
- **Detail page:** one page per building (history, key features, year built, location, photos)
- **Health check:** `GET /health` on every service

**Later (don't build until asked):**
- Map view (Leaflet + OpenStreetMap, no API key)
- "Near me" / "within X km" search (PostGIS)
- Compare two buildings side by side
- Timeline view by century
- More styles (Greek, Byzantine)
- Ancient art linked to each site

**Out of scope for now:** user accounts, logins, favourites.

## API endpoints

| Method | Path | Purpose | Status |
|---|---|---|---|
| GET | `/health` | Health check | ✅ |
| GET | `/buildings?query=&style_id=&country=&century=&page=` | Search and filter; 24 per page (fixed), oldest first; each card has its hero photo | ✅ |
| GET | `/buildings/featured` | Building of the day (rotates daily, Singapore date) | ✅ |
| GET | `/buildings/{id}` | One building with photos, heights and key features | ✅ |
| GET | `/styles` | Styles with their key features (styles page) | ✅ |
| GET | `/filters` | Filter bar options: styles, countries, centuries | ✅ |
| GET | `/stats` | Home page stats: counts, year span, last updated | ✅ |
| POST | `/internal/buildings` | Used only by the importer | Planned |

Search details: `query` ignores case and accents (`fold()`); `country` is an exact match
(values come from `/filters`); `century` is negative for BC and never 0.

## Services

| Service | Job | Notes |
|---|---|---|
| `frontend` | Serves the React pages | Calls the API only, never the DB |
| `buildings-api` | Search, filter, building details | **The only service that reads or writes the database** |
| `importer` | Pulls buildings from Wikidata on a schedule | Sends data to the API via `POST /internal/buildings`; never touches the DB directly |
| `db` | Postgres | Official `postgres` image, seeded from `db/seed.sql` |

Rule: one container per job. Don't add a new service without a reason I can explain in an interview.

## Repo layout

```
ancient-atlas/
├── CLAUDE.md
├── docker-compose.yml
├── .env.example        # committed, placeholder values
├── .env                # NOT committed
├── README.md
├── docs/progress-log.md
├── frontend/           # React + Vite, Dockerfile
├── api/                # FastAPI, Dockerfile (planned)
│   ├── main.py
│   ├── controllers/    # HTTP only: params, validation, status codes
│   ├── services/       # logic: builds DTOs, combines repositories
│   ├── repositories/   # data access only (fake data now, SQL later)
│   ├── models/
│   │   ├── entities/   # one class per table, fields match the columns
│   │   └── dto/        # API response shapes (file name = class name)
│   ├── utils/
│   └── tests/          # pytest; conftest.py swaps in TEST_ data with monkeypatch
├── importer/           # Python worker, Dockerfile
└── db/
    ├── schema.sql      # tables, checks, indexes (diagram: docs/schema.md)
    └── seed.sql        # ~30 buildings, 10 per style (planned)
```

Request flow: controller → service → repository. Repositories never call each other;
services may use several.

## Data model

Source of truth: `db/schema.sql`; diagram and notes in `docs/schema.md`.

| Table | Holds |
|---|---|
| `styles` | roman / romanesque / gothic: period (`start_year`, `end_year`) and styles-page text |
| `style_features` | 5 key features per style, ordered by `position` |
| `buildings` | name, `search_name` (generated, for search), type, substyle, summary, history, city, country, `year_built`, `is_year_built_approx`, materials, architects, latitude, longitude, `wikidata_id`, `wikipedia_url` |
| `building_images` | photos; `position` 0 = hero photo |
| `building_heights` | heights per part (tower, spire), with `end_date` if no longer true |
| `building_features` | key parts, from Wikidata (P527) or AI-drafted (`source`) |

- Years are integers, negative = BC, never 0. Century is computed, not stored.
- Images are links (Wikimedia Commons), never stored in the database.

## Commands

```bash
docker compose up --build        # start everything
docker compose down -v           # stop and wipe the database volume
docker compose logs -f api       # follow one service's logs
docker compose ps                # check health status
```

API on its own (no Docker yet), from `api/`:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn main:app --reload        # http://localhost:8000/docs
pytest -v                        # run the tests
```

## Conventions

- **All config through environment variables.** No hard-coded hosts, ports or passwords.
  Every new variable goes into `.env.example` too.
- **Every service has `GET /health`** returning 200, and a `healthcheck` in Compose.
  Later phases (rollback, load balancer) depend on this.
- **Stateless containers.** No data written inside a container; everything goes to Postgres.
- **Multi-stage Dockerfiles**, small base images (`python:3.12-slim`, `nginx:alpine`),
  run as a non-root user, pin image versions (no `:latest`).
- Services find each other by Compose service name (e.g. the API connects to host `db`).
- Small commits, one working step at a time. Conventional commit messages
  (`feat:`, `fix:`, `chore:`, `docs:`).

## Rules — do not break

- **Never commit secrets.** `.env` stays in `.gitignore`. If you see a secret in a diff, stop and tell me.
- **ECS before EKS.** Do not introduce Kubernetes until the ECS phases are done.
- **AWS costs:** when we reach AWS, everything must be destroyable with `terraform destroy`.
  Use the smallest sizes (db.t4g.micro, Single-AZ). Flag anything that bills hourly
  (NAT Gateway, ALB, EKS) before creating it.
- **No code, config or architecture from my employer.** Everything is written from scratch.
- Don't add user accounts or logins yet; out of scope for now.

## How to work with me

- **Explain the why**, briefly, especially for Docker, networking, Terraform and AWS concepts.
  I need to be able to explain every line in an interview.
- Prefer the simple, standard solution over the clever one.
- Before a big change (new service, new tool, restructure), outline the plan and wait for my OK.
- When something breaks, show me how you found the cause (which log, which command),
  not just the fix.
- After finishing a step, suggest a one-line entry for `docs/progress-log.md`
  (what was built / what broke / how it was fixed).

## Roadmap

1. **Containerise** — API → add DB → add frontend → add importer. Done when `docker compose up`
   runs all services healthy and the 30 buildings are searchable in the browser.
2. **Terraform** — VPC, ECS, RDS, ALB; dev and prod; reusable ECS service module.
3. **CI/CD** — test → build image → deploy dev → approve → prod (multi-service).
4. **Safe releases** — blue/green or canary, auto-rollback on failed health checks.
5. **Observability** — Prometheus + Grafana, logs, alerts.
6. **Scaling** — autoscaling + load test (optional Redis cache).
7. **Platform layer** — template to create a new service in one command.
8. **Later** — same app on Kubernetes (kind locally, then EKS for one day).
