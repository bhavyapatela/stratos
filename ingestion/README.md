# Ingestion (`ingestion/`)

Data collection layer for STRATOS.

## Responsibilities
- Acquire raw competitive and match data from authorized external sources.
- Store immutable raw payloads in `data/raw/` (gitignored) or staging tables.
- Handle rate limiting, retries, and source-specific schemas.

> **Note:** Do not hardcode API keys or credentials. Use environment variables defined in `.env`.
