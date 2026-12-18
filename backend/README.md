# Backend — Document Copilot API

FastAPI service for Document Copilot. Handles auth, retrieval, LLM orchestration, grounding, and persistence.

## Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) (dependency + project management)
- A `.env` file in `backend/` with the required env vars (see `.env` for the template):
  - `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`
  - `DATABASE_URL` (direct Postgres connection, not the pooler)
  - `OPENAI_API_KEY`
  - `ALLOWED_ORIGINS` (comma-separated list of allowed browser origins)

## Setup

```bash
cd backend
uv sync --dev
```

This installs all runtime + dev dependencies and installs `app/` as an editable package so `from app...` imports work from any working directory.

## Run the API

```bash
cd backend
uv run uvicorn app.main:app --reload
```

The server starts on `http://127.0.0.1:8000`. The `--reload` flag restarts on file changes during development.

To use a different host or port:

```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

## Health check

```bash
curl http://127.0.0.1:8000/health
# {"status":"ok"}
```

## Database migrations

```bash
cd backend
uv run alembic upgrade head        # apply migrations
uv run alembic revision --autogenerate -m "description"  # create a new migration
```

Use the direct Supabase database connection (not the transaction pooler) for migrations.

## Tests

```bash
cd backend
uv run pytest                              # all tests
uv run pytest -m "not integration"        # fast unit suite (no network / no DB)
```

## Lint

```bash
cd backend
uv run ruff check .
uv run ruff format .
```

## Project layout

```
backend/
├── app/
│   ├── main.py          # FastAPI entrypoint + CORS + health check
│   ├── config.py        # Pydantic settings — single source of truth for env
│   ├── api/             # FastAPI routers
│   ├── auth/            # Supabase JWT verification
│   ├── chat/            # turn orchestration + streaming
│   ├── assistant/       # PydanticAI agent
│   ├── retrieval/       # pgvector + full-text search, RRF fusion
│   ├── grounding/       # citation validation
│   ├── database/        # SQLAlchemy models, Supabase client
│   └── prompts/         # prompt/instruction templates
├── ingest/              # one-off ingestion scripts
├── tests/
├── alembic/             # migrations
├── pyproject.toml
└── .env
```
