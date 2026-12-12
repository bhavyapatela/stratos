# STRATOS Architecture Overview

## 1. Architectural Philosophy

STRATOS is designed as a **local-first, modular monolith** within a single monorepo.

- **No Microservices:** Early-stage research and data engineering projects suffer from premature distribution. Keeping `ingestion`, `processing`, `analytics`, and `backend` as cleanly separated Python packages/modules avoids network overhead, deployment complexity, and distributed debugging.
- **Reproducibility & Separation of Concerns:** Data collection (`ingestion`), transformation (`processing`), modeling (`analytics`), and serving (`backend`) are strictly decoupled by responsibility.
- **Local-First & Free to Run:** All core services (FastAPI, Next.js, PostgreSQL via Docker Compose) run locally on Windows, macOS, or Linux without cloud dependencies.

---

## 2. System Layers

### `ingestion/`
- Responsible for acquiring raw data from authorized sources (e.g., VCT match logs, future Riot API / RSO endpoints).
- Outputs raw, immutable payloads into `data/raw/` (gitignored) or staging tables.

### `processing/`
- Uses **Polars** (for high-performance, memory-efficient batch transforms) and **Pandas** (for interoperability with statistical/ML libraries).
- Cleans, normalizes, and engineers features from raw data into `data/processed/` or PostgreSQL.

### `analytics/`
- Houses statistical models (**SciPy**, **Statsmodels**) and machine learning pipelines (**Scikit-learn**).
- Organized by domain:
  - `meta/`: Patch impact analysis, agent/map pick-rate & win-rate forecasting.
  - `player/`: Player rating models, breakout & MVP prediction.
  - `team/`: Team strength estimation, match & season outcome forecasting.

### `backend/`
- **FastAPI** application serving REST endpoints for the frontend and research tools.
- Connects to **PostgreSQL** for structured persistence.
- Exposes `/health` and versioned `/api/v1/*` routes.

### `frontend/`
- **Next.js** (App Router) with **TypeScript**, **Tailwind CSS**, and **Shadcn UI**.
- Provides interactive dashboards for Meta, Player, Team, and (future) Personal Analytics.

### `research/`
- Sandbox for Jupyter notebooks, exploratory data analysis (EDA), and model prototyping before promoting code into `processing/` or `analytics/`.

---

## 3. Data & Security Boundaries

- **Credentials:** All secrets (`.env`, API keys, RSO client secrets) are excluded from Git via `.gitignore`.
- **Datasets:** Raw and processed datasets (`data/raw/`, `data/processed/`, `.csv`, `.parquet`, `.db`) are excluded from Git to keep the repository lightweight and respect data licensing.
