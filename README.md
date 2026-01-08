# Contextual News Data Retrieval System (FastAPI + PostgreSQL)

A production-ready news aggregation and retrieval platform with search, trending, deduplication, optional LLM summaries, and a modern web UI.

## Architecture

```
+-------------------+        +-------------------+
|  Next.js Frontend | <----> |  FastAPI Backend  |
+-------------------+        +-------------------+
          |                            |
          |                            v
          |                    PostgreSQL (articles, summaries)
          |                            |
          |                            v
          |                         Redis (cache/rate-limit)
          |                            |
          |                            v
          |                       Arq Worker (ingestion)
```

**Background jobs:** Arq was chosen for async-native jobs that work with FastAPI’s async stack and Redis, keeping the runtime light without additional brokers.

## Folder Structure

```
backend/
  app/
    api/               # API modules (future expansion)
    core/              # settings + logging
    db/                # DB session + base
    ingestion/         # adapters
    models/            # SQLAlchemy models
    observability/     # tracing
    ranking/           # scoring
    schemas/           # pydantic responses
    services/          # ingestion + summarization
    utils/             # cache + dedup + rate limit
    tests/             # pytest
  alembic/
  alembic.ini
  Dockerfile
frontend/
  components/
  pages/
  styles/
  tests/
  Dockerfile
```

## Setup

### Local Development (Docker)

```bash
docker-compose up --build
```

### Environment Files

Copy example envs:

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

## API Examples

```bash
curl http://localhost:8000/health
curl "http://localhost:8000/v1/articles?page=1&page_size=20"
curl "http://localhost:8000/v1/search?q=ai"
curl "http://localhost:8000/v1/trending?window_hours=24&limit=10"
```

### Admin Ingestion (API Key)

```bash
curl -X POST http://localhost:8000/v1/admin/ingest \
  -H "X-API-Key: dev-key"
```

### Summarize Article

```bash
curl -X POST http://localhost:8000/v1/articles/<id>/summarize
```

## Testing

```bash
make test
```

## Linting

```bash
make lint
```

## Ingestion

Ingestion is provided via adapters:
- RSS adapter
- HTML adapter

Trigger ingestion via `/v1/admin/ingest` or integrate with Arq for scheduled runs.

## Production Profile

```bash
docker-compose --profile prod up --build
```

## OpenAPI

FastAPI provides OpenAPI at:
- `http://localhost:8000/docs`
- `http://localhost:8000/openapi.json`
