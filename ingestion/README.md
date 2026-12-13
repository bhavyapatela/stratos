# Ingestion (`ingestion/`)

Data collection layer for STRATOS.

## Responsibilities
- Acquire raw competitive and match data from authorized external sources.
- Store immutable raw payloads in `data/raw/` (gitignored) or staging tables.
- Handle rate limiting, retries, and source-specific schemas.

> **Note:** Do not hardcode API keys or credentials. Use environment variables defined in `.env`.

## Bounded VCT Ingestion
1. Ensure PostgreSQL is running and `DATABASE_URL` in `.env` points to your local `stratos_db`.
2. Apply Alembic migrations from `backend/`:
   ```powershell
   cd backend
   .\.venv\Scripts\alembic.exe upgrade head
   ```
3. Run a bounded date-windowed ingestion:
   ```powershell
   cd backend
   $env:PYTHONPATH=".;.."
   .\.venv\Scripts\python.exe ../ingestion/scripts/ingest_vct.py --start 2026-01-01T00:00:00Z --end 2026-12-31T23:59:59Z --max-series 10
   ```
