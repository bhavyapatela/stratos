# STRATOS — Historical VCT Dataset Assessment

- **Source:** GRID x Riot Open Access (`central-data/graphql`, `live-data-feed/series-state/graphql`)
- **Retrieved At (UTC):** `2026-12-13T10:56:24.937459+00:00`
- **Assessment Script:** [`ingestion/scripts/assess_vct_dataset.py`](../ingestion/scripts/assess_vct_dataset.py)
- **Raw Aggregate Output:** [`data/samples/vct_dataset_assessment.json`](../data/samples/vct_dataset_assessment.json)

---

## 1. Exact Counts vs. Sample-Based Estimates

### Exact Counts (Central Data, `title.id = 6`)
- **Total Accessible VALORANT Series:** `7,226` (reported by `allSeries.totalCount`).
- **Series Fetched in Bounded Run:** `1,000` (20 pages × 50 series, ordered `StartTimeScheduled DESC`).
- **Timeframe of Fetched 1,000 Series:** All `1,000` fall in **2026** (`989` past, `11` future scheduled).
- **Competition Breakdown (within fetched 1,000 series):**
  - `challengers`: `416`
  - `vct_regional_league`: `294` *(note: heuristic matched `Challengers EMEA` stages containing `emea` + `stage`)*
  - `other_or_ambiguous`: `208` *(includes `GRID-TEST`, regional qualifiers, LCQs)*
  - `vct_international`: `82` *(includes `VALORANT Masters - Masters London`, `Champions - Champions Shanghai`, `Game Changers Championship - 2026`)*

### Sample-Based Estimates (Series State, `n = 15` past 2026 series)
- **Response Success Rate:** `15 / 15` (`100%`) non-null, `0` null, `0` failed.
- **Completion & Validity:** `14 / 15` `finished: true`, `15 / 15` `valid: true`.
- **Games & Maps:** `45` games total; `45 / 45` (`100%`) populated `map.name`.
- **Teams & Players:** `90` team appearances (`0` missing IDs); `450` player appearances (`0` missing IDs).
- **Agent (`character.name`) Population:** `450 / 450` (`100%`) populated in 2026 samples (compared to `0%` in the 2022 `562389` sample).

---

## 2. Pagination, Rate Limits & Access Restrictions

- **1,000-Series Cursor Depth Limit:** Central Data pagination succeeded for **20 pages (1,000 series)** and returned a GraphQL error on **Page 21** (`Page 21 failed: GRID GraphQL query returned errors.`).
  - **Implication:** Unfiltered cursor pagination cannot walk all `7,226` series in one pass. Historical ingestion for 2022–2025 must slice queries by `startTimeScheduled` date windows or `tournament.id`.
- **Sequential Pacing:** `0.15s` delay between requests avoided rate-limit errors across 20 Central Data pages + 15 Series State queries.
- **Test/Noise Data:** `GRID-TEST` tournaments appear in Central Data and must be filtered out during ingestion.

---

## 3. Recommendations for STRATOS MVP Research

1. **Primary Dataset Scope:** Focus MVP ingestion on **2025–2026 VCT International (`Masters`, `Champions`) and VCT Regional Leagues (`Americas`, `EMEA`, `Pacific`, `China`)**, where `seriesState` completeness (maps, rosters, agents, round scores) is `100%` in sampled 2026 matches.
2. **Exclude Early 2022–2023 Challengers for Agent-Dependent Models:** Earlier 2022 series (e.g., `562389`) omit `character.name`, making them unsuitable for Meta/Agent Intelligence without secondary enrichment.
3. **Ingestion Architecture:** Use `startTimeScheduled` date-windowed queries (keeping each window under 1,000 series) and explicitly exclude `GRID-TEST` tournaments.
