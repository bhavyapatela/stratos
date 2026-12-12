# STRATOS

**VALORANT Competitive Intelligence & Performance Research Engine**

STRATOS is an open-source software engineering, data engineering, and AI/ML research platform designed to analyze competitive VALORANT ecosystems, forecast meta shifts, evaluate player/team performance, and eventually provide personalized player analytics via Riot Sign On (RSO).

---

## Project Objectives

1. **Meta Intelligence** – Analyze VCT data, patch impacts, agent/map trends, and forecast future competitive metas.
2. **Player Intelligence** – Analyze professional player performance and predict breakout players and MVP contenders.
3. **Team Intelligence** – Analyze VCT teams and forecast match and season performance.
4. **Personal Analytics** – Eventually integrate Riot Sign On (RSO) for individual player statistics, trends, and personalized improvement suggestions.

---

## Tech Stack

- **Backend:** Python, FastAPI
- **Data Processing:** Pandas, Polars
- **Database:** PostgreSQL
- **Frontend:** Next.js, TypeScript, Tailwind CSS, Shadcn UI
- **Analytics & ML:** SciPy, Statsmodels, Scikit-learn
- **Infrastructure:** Docker Compose, GitHub Actions

---

## Repository Structure

```text
stratos/
├── .github/workflows/   # CI/CD pipelines (GitHub Actions)
├── analytics/           # Statistical modeling & ML (Meta, Player, Team)
├── backend/             # FastAPI application & API layer
├── data/                # Local data storage (gitignored raw/processed datasets)
├── docs/                # Architecture decisions & technical documentation
├── frontend/            # Next.js + TypeScript + Tailwind + Shadcn UI
├── ingestion/           # Data collection & external source connectors
├── processing/          # ETL, cleaning & feature engineering (Pandas/Polars)
├── research/            # Exploratory notebooks & experiments
├── tests/               # Unit & integration test suites
├── .env.example         # Environment variable template
├── .gitignore           # Git ignore rules
└── docker-compose.yml   # Local-first PostgreSQL setup
```

---

## Getting Started (Local-First)

### Prerequisites
- Python 3.11+
- Node.js 20+ (with `npm` or `pnpm`)
- Docker & Docker Compose (for local PostgreSQL)

### 1. Environment Setup
Copy `.env.example` to `.env` and adjust values if needed:
```powershell
Copy-Item .env.example .env
```

### 2. Start Local Database
```powershell
docker compose up -d
```

### 3. Run Backend (FastAPI)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
```
API health check: `http://localhost:8000/health`

### 4. Run Frontend (Next.js)
```powershell
cd frontend
npm install
npm run dev
```
Frontend URL: `http://localhost:3000`

---

## Documentation
- [Architecture Overview](docs/architecture.md)
