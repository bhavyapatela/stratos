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

### Confirmed Available (Minimal Query)
- `seriesState(id: $seriesId)` root query is accessible with `id`, `started`, `finished`, `valid`, `teams { name won }`, `games { sequenceNumber finished }`.
- For future/unstarted series (e.g., `3027781`), `seriesState` returns `null`.

### Unavailable / Rejected in Open Access (Rich Query)
- The rich `seriesState` query requesting `teams { score kills deaths }`, `games { map { name } teams { players { character { id name } kills deaths assists } } segments { id type sequenceNumber finished } }` returned a GraphQL validation error (`GRID GraphQL query returned errors.`).
- **Note:** Exact schema differences between Open Access and Commercial tiers must be inspected per-field before assuming availability.

### Not Yet Verified
- **Completed Match State Payload:** Because the discovery script selected the newest series (`3027781`, scheduled for `2026-12-20`), `seriesState` returned `null`. Querying a **completed** historical series (e.g., `562389` or a recent completed VCT match) is required to verify which team, player, agent, and round-level fields are populated in `seriesState` for completed VALORANT matches.
- **ACS / Granular Performance Stats:** Not yet verified in `seriesState` under Open Access.
- **File Download API & Series Events API:** Out of scope for this milestone and not verified.
