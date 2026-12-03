# Ancient Atlas

A searchable atlas of Roman, Romanesque and Gothic buildings.

The app is deliberately simple. The real goal is the engineering around it: this project is run
like a small company to build a Cloud / DevOps → Platform Engineering portfolio, from Docker Compose
to Terraform, AWS ECS, CI/CD, safe releases and observability.

## Status

**Phase 1: Containerise** (local only). The UI is designed, the database schema is in
[`db/schema.sql`](db/schema.sql), and the API runs locally with sample data (not yet in Docker).

## Stack

| Part | Choice |
|---|---|
| Frontend | React + Vite, served by nginx |
| API | Python 3.12, FastAPI |
| Database | PostgreSQL 16 (Amazon RDS later) |
| Local run | Docker Compose |
| Later | Terraform, Amazon ECS (Fargate), RDS, ALB, GitHub Actions, Prometheus + Grafana |

## Services

| Service | Job |
|---|---|
| `frontend` | Serves the React pages; calls the API only |
| `buildings-api` | Search, filter and building details; the only service that touches the database |
| `importer` | Pulls buildings from Wikidata on a schedule and sends them to the API |
| `db` | Postgres, seeded with ~30 buildings |

## Run the API locally

From the `api` folder (first time only: `python3 -m venv .venv`):

```bash
cd api
source .venv/bin/activate          # once per terminal
pip install -r requirements-dev.txt
uvicorn main:app --reload          # http://127.0.0.1:8000/docs
```

Run the tests (in another terminal, venv active):

```bash
pytest -v
```

## UI design

Clickable HTML mockups of the four screens are in [`docs/design/`](docs/design/): open
`index.html` in a browser and click through home (browse, search, filter), building detail,
styles guide and map. They use sample data and plain JavaScript; the React frontend will be
built from them.

## Roadmap

1. **Containerise**: API → database → frontend → importer, all healthy under `docker compose up`
2. **Terraform**: VPC, ECS, RDS, ALB; dev and prod
3. **CI/CD**: test → build → deploy dev → approve → prod
4. **Safe releases**: blue/green or canary with auto-rollback
5. **Observability**: Prometheus, Grafana, logs, alerts
6. **Scaling**: autoscaling and load testing
7. **Platform layer**: create a new service from a template in one command
8. **Later**: the same app on Kubernetes

## Data sources

Building data from [Wikidata](https://www.wikidata.org/). Photographs from
[Wikimedia Commons](https://commons.wikimedia.org/), credited per image. Map data © OpenStreetMap contributors.
