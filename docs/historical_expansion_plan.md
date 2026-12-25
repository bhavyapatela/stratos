  # STRATOS — Historical VCT Dataset Expansion Plan (2025–2026)

  **Status:** Proposed (Awaiting Approval — No Bulk Ingestion Executed Yet)

  ---

  ## 1. Available VALORANT Series & Competition Grouping

  Based on [`docs/historical_dataset_assessment.md`](historical_dataset_assessment.md) and [`data/samples/vct_dataset_assessment.json`](../data/samples/vct_dataset_assessment.json):
  - **Total Accessible VALORANT Series (`title.id = 6`):** `7,226` (spanning `2022-05-09` to `2026-12-20`).
  - **Priority Tiers:**
    1. **Tier 1 — VCT International (`vct_international`):** `Masters`, `Champions`, `LOCK//IN`.
    2. **Tier 2 — VCT Regional Leagues (`vct_regional_league`):** `Americas`, `EMEA`, `Pacific`, `China` (Kickoff, Stage 1/2, LCQ).
    3. **Tier 3 — Challengers & Qualifiers (`challengers`):** `Challengers NA/EMEA/BR/DACH/France/Spain/MENA/Türkiye`, etc. (stored with original tournament names preserved).
    4. **Excluded:** `GRID-TEST` tournaments and future scheduled series (`startTimeScheduled > now_utc`).

  ---

  ## 2. Estimated Accessible Series Counts (2025–2026)

  - **2026 (Observed in 1,000-series DESC sample):** `1,000+` series (`~8.2%` VCT International, `~29.4%` VCT Regional/EMEA, `~41.6%` Challengers, `~20.8%` Qualifiers/Other).
  - **2025 (Estimated):** ~`1,500–2,200` series (full VCT 2025 season + Challengers), based on `7,226` total series across 2022–2026 (~4.5 years).
  - **Combined 2025–2026 Target:** ~`2,500–3,200` total series, of which **~`800–1,200`** are Tier 1 & Tier 2 (VCT International + Regional Leagues).

  ---

  ## 3. Completed Series & Series State Availability

  - **2026 Sample (`n = 15`):** `100%` non-null `seriesState`, `93.3%` (`14/15`) `finished=true`, `100%` `valid=true`, `100%` `map.name` and `character.name`.
  - **100-Series Validation (`n = 100`):** `98%` `finished=true`, `87%` `valid=true`, `99.7%` non-NULL `agent_name` (`2,210 / 2,217`).
  - **Risk:** Earlier 2025 series may have slightly higher `valid=false` or `agent_name IS NULL` rates; `MetaAnalyticsService` already isolates `finished_and_valid` by default.

  ---

  ## 4. Pagination & Date-Window Limitations

  - **1,000-Series Cursor Limit:** Central Data `allSeries` fails on Page 21 (`> 1,000` items).
  - **Mitigation (Already Implemented):** `generate_date_windows(window_days=14, overlap_days=1)` in [`ingestion/pipeline.py`](../ingestion/pipeline.py) keeps each window well under `1,000` series, with `1`-day overlap and `grid_series_id` deduplication.

  ---

  ## 5. Safe, Resumable & Idempotent Ingestion Strategy

  - **No Schema or Pipeline Changes Required:** [`ingestion/pipeline.py`](../ingestion/pipeline.py) already supports:
    - Date-windowed execution (`--start`, `--end`, `--max-series`).
    - Idempotent upserts with field-level change detection (`0` duplicate rows on rerun).
    - `GRID-TEST` exclusion and future-series skipping.
  - **Phased Execution Plan (Quarter-by-Quarter):**
    1. **Phase A (2026 Q1–Q4):** Run `2026-01-01` to `2026-12-31` in 3-month chunks.
    2. **Phase B (2025 Q1–Q4):** Run `2025-01-01` to `2025-12-31` in 3-month chunks.
    3. **Post-Phase Audit:** Verify row counts, `finished_and_valid` ratio, and `agent_name IS NULL` rate after each chunk.

  ---

  ## 6. Rate Limits, Concurrency & Retries

  - **Concurrency:** `asyncio.Semaphore(3)` (conservative; validated with `0` HTTP 429s across 100 series).
  - **Pacing & Retries:** `0.1s` delay between Central Data pages + `execute_with_retry(max_retries=3, base_delay=0.5s)` exponential backoff.

  ---

  ## 7. Expected Database Growth & Duration

  - **Observed Baseline (100 series):** `221` games, `2,217` player appearances in `~1m 33s` (~`0.93s/series`).
  - **Projected 2025–2026 (~3,000 series):**
    - `games`: ~`6,600` rows
    - `player_game_appearances`: ~`66,000` rows
    - **Estimated Duration:** ~`45–50 minutes` total (run in ~`10–15 minute` quarterly chunks).
    - **PostgreSQL Storage:** < `50 MB` (easily handled locally).

  ---

  ## 8. Duplicate Prevention & Data Preservation

  - Unique constraints on `grid_tournament_id`, `grid_team_id`, `grid_player_id`, `grid_series_id`, `grid_game_id`, and composite keys `(series_id, team_id)`, `(game_id, team_id)`, `(game_id, player_id)`.
  - Unchanged records are skipped (`retrieved_at` preserved); only changed or new records are written.
