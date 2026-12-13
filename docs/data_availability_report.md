# STRATOS — GRID x Riot Open Access Data Availability Report

- **Source:** GRID x Riot Open Access (`central-data/graphql`, `live-data-feed/series-state/graphql`)
- **Retrieved At (UTC):** `2026-12-12T12:18:36.651193+00:00`
- **Sample Output:** [`data/samples/vct_discovery_sample.json`](../data/samples/vct_discovery_sample.json)
- **Discovery Script:** [`ingestion/discover_vct.py`](../ingestion/discover_vct.py)

---

## 1. Central Data API (`central-data/graphql`)

### Confirmed Available
- **Total Series Count:** `16,050` series accessible via `allSeries`.
- **Titles Observed:**
  - `6`: `Valorant`
  - `3`: `League of Legends`
- **Tournaments & Stages Observed (Sample):**
  - `834197`: `Pacific - LCQ (Regional Qualifier: Regional Qualifier)`
  - `837019`: `Americas - Americas LCQ (Regional Finals: Regional Finals)`
  - `837017`: `Americas - Americas LCQ (Round 1: Round 1)`
  - `834365`: `Latin America - LATAM Qualifier Finals (Regional Finals: Regional Finals)`
  - `834193`: `All SEA - South East Asia Qualifier Playoffs (Regional Qualifier: Regional Qualifier)`
  - `836850`: `Japan - Japan Qualifier Playoffs (Regional Qualifier: Regional Qualifier)`
  - `106016`: `Challengers DACH - Split 2 (Regular Season: Regular Season)`
- **Pagination & Ordering:**
  - Cursor-based pagination (`first`, `after`, `pageInfo { hasNextPage endCursor }`) is confirmed working.
  - Ordering by `StartTimeScheduled` (`ASC` and `DESC`) is confirmed working.
- **Series Metadata Fields:**
  - `id`, `startTimeScheduled`, `title { id name }`, `tournament { id name }`, `format { name }`, `teams { baseInfo { id name } }`.

### Historical Coverage Limitations
- **Earliest Accessible Series:** `2022-05-09T17:00:00Z` (Series ID `562389`, `Challengers DACH - Split 2`).
- **Latest Accessible Series:** `2026-12-20T08:00:00Z` (Series ID `3027781`, `Pacific - LCQ` — future scheduled match with `TBD-1` vs `TBD-2`).
- **Implication:** Central Data includes both historical schedules back to May 2022 and upcoming scheduled matches.

---

## 2. Series State API (`live-data-feed/series-state/graphql`)

Verified against completed VALORANT series **`562389`** (`Challengers DACH - Split 2`, `2022-05-09T17:00:00Z`, `Angry Titans` vs `ALTERNATE aTTaX`) via [`ingestion/explore_series_state.py`](../ingestion/explore_series_state.py).
Sample output: [`data/samples/series_state_exploration.json`](../data/samples/series_state_exploration.json).

### Confirmed Available Fields
- **`seriesState` root:**
  - `id` (`ID` / string)
  - `started` (`Boolean`)
  - `finished` (`Boolean`)
  - `valid` (`Boolean`)
- **`seriesState.teams[]`:**
  - `id` (`ID` / string)
  - `name` (`String`)
  - `won` (`Boolean`)
  - `score` (`Int` — map wins in series)
  - `kills` (`Int` — series-level team kills)
  - `deaths` (`Int` — series-level team deaths)
  - `players[]`: `id` (`UUID` string), `name` (`String`)
- **`seriesState.games[]`:**
  - `id` (`UUID` string)
  - `sequenceNumber` (`Int`)
  - `finished` (`Boolean`)
  - `map`: `name` (`String`, e.g. `"Bonsai"`, `"Ascent"`)
- **`seriesState.games[].teams[]`:**
  - `id` (`ID` / string), `name` (`String`), `won` (`Boolean`), `score` (`Int` — round score per map)
  - `players[]`: `id` (`UUID` string), `name` (`String`), `character { id name }` (schema-supported; omitted/null in 2022 sample)

### Unavailable / Rejected in Open Access
- `seriesState.format { name bestOf }` — rejected by GraphQL schema validation.
- `seriesState.games[].teams[].players[]` with `kills`, `deaths`, `assists` — rejected by GraphQL schema validation.
- `seriesState.games[].segments[]` (`id`, `type`, `sequenceNumber`, `finished`) — rejected by GraphQL schema validation.

### Not Yet Verified
- **ACS / Granular Combat Stats:** Not yet verified in `seriesState` under Open Access.
- **Recent VCT Series `character` Population:** Whether `character { id name }` is populated for 2024–2026 VCT matches (it was omitted in the 2022 `562389` sample).
- **File Download API & Series Events API:** Out of scope for this milestone and not verified.
