# STRATOS — 100-Series Ingestion Validation Report

- **Date (UTC):** `2026-12-13`
- **Pipeline:** [`ingestion/scripts/ingest_vct.py`](../ingestion/scripts/ingest_vct.py) (`--start 2026-01-01T00:00:00Z --end 2026-12-31T23:59:59Z --max-series 100`)
- **Database:** PostgreSQL 18 (`stratos_db`, Alembic revision `0001_initial_schema`)

---

## 1. Ingestion Run Summary

- **Initial 100-Series Run** (building on 10 existing series):
  - `inserted=90`, `updated=0`, `skipped=10`, `failed=0`
  - **Duration:** `1m 33s`
- **Idempotency Rerun (same 100 series):**
  - `inserted=0`, `updated=0`, `skipped=100`, `failed=0`

---

## 2. Database Table Audit (All 8 Tables)

| Table | Row Count | Notes |
| --- | ---: | --- |
| `competitions` | 10 | `GRID-TEST` excluded |
| `teams` | 84 | Unique `grid_team_id` |
| `players` | 432 | Unique `grid_player_id` |
| `series` | 100 | `0` missing `retrieved_at` |
| `series_teams` | 196 | Series-level `map_wins` & team K/D |
| `games` | 221 | `0` missing `map_name` |
| `game_team_results` | 442 | Game-level `round_score` |
| `player_game_appearances` | 2,217 | `7` NULL `agent_name` (preserved as `NULL`) |

---

## 3. Integrity & Readiness Assessment

- **Foreign Keys & Orphans:** Enforced at the PostgreSQL level; `0` orphaned records.
- **Deduplication:** Overlapping date-windowed Central Data queries + unique `grid_*_id` and composite constraints (`(series_id, team_id)`, `(game_id, team_id)`, `(game_id, player_id)`) prevented any duplicates.
- **Data Fidelity:** `7 / 2,217` (`0.3%`) player-game appearances had `agent_name IS NULL` in GRID's response and were preserved as `NULL` rather than fabricated.
- **Verdict:** **Ready for larger 2025–2026 ingestion.** The pipeline is idempotent, bounded, resilient to reruns, and maintains strict separation between series-level map wins and game-level round scores.
