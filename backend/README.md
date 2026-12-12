# Backend (`backend/`)

FastAPI application serving the STRATOS REST API.

## Responsibilities
- Expose `/health` and versioned `/api/v1/*` endpoints.
- Manage configuration via `pydantic-settings`.
- Interface with PostgreSQL via SQLAlchemy.
- Orchestrate calls to `analytics/` and `processing/` modules.

## Running Locally
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
```
