"""Historical VCT Dataset Assessment for GRID x Riot Open Access.

Paginates Central Data for VALORANT (title.id = 6), aggregates counts by
year and competition category, and samples Series State responses across
years/categories to quantify data completeness before schema design.
"""

from __future__ import annotations

import asyncio
import json
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from ingestion.sources.grid import (
    CENTRAL_DATA_URL,
    SERIES_STATE_URL,
    GRIDClient,
    GRIDClientError,
)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
OUTPUT_PATH = REPO_ROOT / "data" / "samples" / "vct_dataset_assessment.json"

PAGE_SIZE = 50
MAX_PAGES = 40  # Bounded: up to 2,000 series max per run
SERIES_STATE_SAMPLE_LIMIT = 15

CENTRAL_VALORANT_QUERY = """
query ValorSeriesPage($first: Int!, $after: String) {
  allSeries(
    first: $first
    after: $after
    orderBy: StartTimeScheduled
    orderDirection: DESC
    filter: { titleId: 6 }
  ) {
    totalCount
    pageInfo {
      hasNextPage
      endCursor
    }
    edges {
      node {
        id
        startTimeScheduled
        tournament {
          id
          name
        }
        teams {
          baseInfo {
            id
            name
          }
        }
      }
    }
  }
}
""".strip()

VERIFIED_SERIES_STATE_QUERY = """
query VerifiedSeriesState($seriesId: ID!) {
  seriesState(id: $seriesId) {
    id
    started
    finished
    valid
    teams {
      id
      name
      won
      score
      kills
      deaths
    }
    games {
      id
      sequenceNumber
      finished
      map {
        name
      }
      teams {
        id
        name
        won
        score
        players {
          id
          name
          character {
            id
            name
          }
        }
      }
    }
  }
}
""".strip()


def classify_competition(tournament_name: str) -> str:
    """Conservatively classify competition; never silently force ambiguous names."""
    name = tournament_name.lower()
    if any(k in name for k in ("champions", "masters", "lock//in", "lock in")):
        return "vct_international"
    if any(k in name for k in ("americas", "emea", "pacific", "china")) and (
        "vct" in name or "league" in name or "kickoff" in name or "stage" in name or "lcq" in name
    ):
        return "vct_regional_league"
    if "challengers" in name:
        return "challengers"
    if "game changers" in name:
        return "game_changers"
    return "other_or_ambiguous"


async def run_assessment() -> dict[str, Any]:
    client = GRIDClient()
    now_utc = datetime.now(UTC)

    all_nodes: list[dict[str, Any]] = []
    after: str | None = None
    total_count: int | None = None
    pages_fetched = 0
    pagination_errors: list[str] = []
    truncated_by_bound = False

    # 1. Bounded sequential pagination of Central Data (title.id = 6)
    while pages_fetched < MAX_PAGES:
        try:
            resp = await client.execute_query(
                CENTRAL_DATA_URL,
                CENTRAL_VALORANT_QUERY,
                variables={"first": PAGE_SIZE, "after": after},
            )
        except GRIDClientError as exc:
            pagination_errors.append(f"Page {pages_fetched + 1} failed: {exc}")
            break

        data = resp.get("allSeries", {})
        if total_count is None:
            total_count = data.get("totalCount")

        edges = data.get("edges", [])
        for edge in edges:
            node = edge.get("node")
            if node:
                all_nodes.append(node)

        pages_fetched += 1
        page_info = data.get("pageInfo", {})
        if not page_info.get("hasNextPage") or not page_info.get("endCursor"):
            break
        after = page_info["endCursor"]
        await asyncio.sleep(0.15)
    else:
        truncated_by_bound = True

    # 2. Aggregate Central Data metrics
    by_year: Counter[str] = Counter()
    by_category: Counter[str] = Counter()
    by_year_category: dict[str, Counter[str]] = defaultdict(Counter)
    tournaments_by_category: dict[str, set[str]] = defaultdict(set)
    past_candidates: list[dict[str, Any]] = []
    future_scheduled_count = 0

    for node in all_nodes:
        ts_str = node.get("startTimeScheduled") or ""
        year = ts_str[:4] if len(ts_str) >= 4 else "unknown"
        t_name = (node.get("tournament") or {}).get("name") or "Unknown"
        category = classify_competition(t_name)

        by_year[year] += 1
        by_category[category] += 1
        by_year_category[year][category] += 1
        tournaments_by_category[category].add(t_name)

        try:
            dt = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
            if dt > now_utc:
                future_scheduled_count += 1
            else:
                past_candidates.append(node)
        except ValueError:
            pass

    # 3. Stratified sample of past series across years/categories
    sampled_nodes: list[dict[str, Any]] = []
    seen_buckets: set[tuple[str, str]] = set()
    for node in past_candidates:
        if len(sampled_nodes) >= SERIES_STATE_SAMPLE_LIMIT:
            break
        year = (node.get("startTimeScheduled") or "")[:4]
        cat = classify_competition((node.get("tournament") or {}).get("name") or "")
        bucket = (year, cat)
        if bucket not in seen_buckets:
            seen_buckets.add(bucket)
            sampled_nodes.append(node)

    # Fill remaining sample slots if fewer than limit
    for node in past_candidates:
        if len(sampled_nodes) >= SERIES_STATE_SAMPLE_LIMIT:
            break
        if node not in sampled_nodes:
            sampled_nodes.append(node)

    # 4. Query Series State for sampled series
    state_summary = {
        "sampled_count": len(sampled_nodes),
        "successful_non_null": 0,
        "null_responses": 0,
        "failed_responses": 0,
        "finished_true": 0,
        "valid_true": 0,
        "total_games": 0,
        "total_team_appearances": 0,
        "total_player_appearances": 0,
        "player_appearances_with_character": 0,
        "games_with_map_name": 0,
        "missing_team_ids": 0,
        "missing_player_ids": 0,
    }
    sample_errors: list[str] = []

    for node in sampled_nodes:
        sid = str(node["id"])
        try:
            resp = await client.execute_query(
                SERIES_STATE_URL,
                VERIFIED_SERIES_STATE_QUERY,
                variables={"seriesId": sid},
            )
            state = resp.get("seriesState")
            if state is None:
                state_summary["null_responses"] += 1
                continue

            state_summary["successful_non_null"] += 1
            if state.get("finished") is True:
                state_summary["finished_true"] += 1
            if state.get("valid") is True:
                state_summary["valid_true"] += 1

            games = state.get("games") or []
            state_summary["total_games"] += len(games)
            for g in games:
                if (g.get("map") or {}).get("name"):
                    state_summary["games_with_map_name"] += 1
                for t in g.get("teams") or []:
                    state_summary["total_team_appearances"] += 1
                    if not t.get("id"):
                        state_summary["missing_team_ids"] += 1
                    for p in t.get("players") or []:
                        state_summary["total_player_appearances"] += 1
                        if not p.get("id"):
                            state_summary["missing_player_ids"] += 1
                        if (p.get("character") or {}).get("name"):
                            state_summary["player_appearances_with_character"] += 1

            await asyncio.sleep(0.15)
        except GRIDClientError as exc:
            state_summary["failed_responses"] += 1
            sample_errors.append(f"Series {sid}: {exc}")

    return {
        "retrieved_at_utc": now_utc.isoformat(),
        "central_data": {
            "total_valorant_series_reported": total_count,
            "series_fetched_in_run": len(all_nodes),
            "pages_fetched": pages_fetched,
            "truncated_by_max_pages_bound": truncated_by_bound,
            "future_scheduled_in_fetched": future_scheduled_count,
            "past_in_fetched": len(past_candidates),
            "counts_by_year_in_fetched": dict(sorted(by_year.items())),
            "counts_by_category_in_fetched": dict(by_category),
            "counts_by_year_and_category": {
                y: dict(c) for y, c in sorted(by_year_category.items())
            },
            "sample_tournaments_by_category": {
                cat: sorted(list(names))[:10]
                for cat, names in tournaments_by_category.items()
            },
            "pagination_errors": pagination_errors,
        },
        "series_state_sample": state_summary,
        "sample_errors": sample_errors,
    }


def main() -> None:
    data = asyncio.run(run_assessment())
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"Assessment complete. Saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
