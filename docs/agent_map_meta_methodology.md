# STRATOS — Agent & Map Meta Methodology (Phase 1)

- **Service:** [`analytics/meta/service.py`](../analytics/meta/service.py) (`MetaAnalyticsService`)
- **Sample Output:** [`data/samples/agent_map_meta_sample.json`](../data/samples/agent_map_meta_sample.json)
- **Tests:** [`tests/test_meta_analytics.py`](../tests/test_meta_analytics.py)

---

## 1. Data Scope & Filtering

Every query accepts `MetaFilter(start_date, end_date, competition_ids, scope)`:
- **`finished_and_valid` (default):** Includes only `Series.finished IS TRUE AND Series.valid IS TRUE`.
- **`finished`:** Includes `Series.finished IS TRUE`.
- **`all`:** Includes all ingested series.

`get_scope_summary()` always reports `total_series_in_db`, `eligible_series`, `excluded_series`, `eligible_games`, `eligible_team_games`, `non_null_agent_appearances`, and `null_agent_appearances`.

---

## 2. Metrics & Exact Denominators

1. **Agent Appearance Share (`%`):**
   - `appearances(agent) / non_null_agent_appearances * 100`
   - Unit: Player-game appearance (`NULL` `agent_name` excluded from denominator and reported separately).
2. **Agent Pick Rate (`%`):**
   - `team_games_picked(agent) / eligible_team_games * 100`
   - Unit: Team-per-game (`(game_id, team_id)`).
3. **Agent Pick Rate by Map (`%`):**
   - `team_games_picked(agent, map) / eligible_team_games(map) * 100`
   - Kept separate from map popularity.
4. **Map Popularity (`%`):**
   - `games(map) / total_games_with_non_null_map * 100`
   - Unit: Game (`games`).
5. **Agent Composition Frequency (`%`):**
   - Unit: Complete 5-agent team-per-game (`len(players) == 5` and `0` `NULL` `agent_name`s).
   - Incomplete team-games (e.g. `7 / 442` in the 100-series dataset) are excluded and reported in `excluded_incomplete_team_games`.
6. **Team-Specific Agent Preferences:**
   - Reports both `appearance_share_pct` (`appearances / team_non_null_appearances`) and `pick_rate_pct` (`team_games_picked / team_games_played`).

---

## 3. Limitations
- **Sample Scope:** The current 100-series dataset spans only `2026-01-05` to `2026-01-22` and is heavily skewed toward Challengers (`88 / 100` series).
- **Descriptive Only:** Metrics are strictly descriptive; no causal claims or predictive models are made.
