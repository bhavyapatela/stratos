"""VCT Data Discovery Engine for GRID x Riot Open Access.

Investigates available VALORANT tournaments, series, pagination, historical
coverage, and Series State schema fields without downloading large datasets.
"""

from __future__ import annotations

import asyncio
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from ingestion.sources.grid import (
    CENTRAL_DATA_URL,
    SERIES_STATE_URL,
    GRIDClient,
    GRIDClientError,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
SAMPLE_OUTPUT_PATH = REPO_ROOT / "data" / "samples" / "vct_discovery_sample.json"

CENTRAL_SERIES_QUERY = """
query DiscoverSeries($first: Int!, $after: String, $orderDirection: OrderDirection) {
  allSeries(first: $first, after: $after, orderBy: StartTimeScheduled, orderDirection: $orderDirection) {
    totalCount
    pageInfo {
      hasNextPage
      endCursor
    }
    edges {
      node {
        id
        startTimeScheduled
        title {
          id
          name
        }
        tournament {
          id
          name
        }
        format {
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

SERIES_STATE_RICH_QUERY = """
query DiscoverSeriesState($seriesId: ID!) {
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
          kills
          deaths
          assists
        }
      }
      segments {
        id
        type
        sequenceNumber
        finished
      }
    }
  }
}
""".strip()

SERIES_STATE_MINIMAL_QUERY = """
query DiscoverSeriesStateMinimal($seriesId: ID!) {
  seriesState(id: $seriesId) {
    id
    started
    finished
    valid
    teams {
      name
      won
    }
    games {
      sequenceNumber
      finished
    }
  }
}
""".strip()


async def run_discovery() -> dict[str, Any]:
    """Run bounded discovery against Central Data and Series State."""
    client = GRIDClient()
    results: dict[str, Any] = {
        "retrieved_at_utc": datetime.now(UTC).isoformat(),
        "central_data": {},
        "series_state": {},
        "errors": [],
    }

    # 1. Fetch newest series (DESC) + test pagination
    newest_page = await client.execute_query(
        CENTRAL_DATA_URL,
        CENTRAL_SERIES_QUERY,
        variables={"first": 20, "after": None, "orderDirection": "DESC"},
    )
    all_series_desc = newest_page.get("allSeries", {})
    total_count = all_series_desc.get("totalCount")
    page_info = all_series_desc.get("pageInfo", {})
    edges_desc = all_series_desc.get("edges", [])

    # 2. Fetch second page if available to verify cursor pagination
    second_page_count = 0
    if page_info.get("hasNextPage") and page_info.get("endCursor"):
        page_2 = await client.execute_query(
            CENTRAL_DATA_URL,
            CENTRAL_SERIES_QUERY,
            variables={
                "first": 5,
                "after": page_info["endCursor"],
                "orderDirection": "DESC",
            },
        )
        second_page_count = len(page_2.get("allSeries", {}).get("edges", []))

    # 3. Fetch oldest series (ASC) to check historical coverage
    oldest_page = await client.execute_query(
        CENTRAL_DATA_URL,
        CENTRAL_SERIES_QUERY,
        variables={"first": 5, "after": None, "orderDirection": "ASC"},
    )
    edges_asc = oldest_page.get("allSeries", {}).get("edges", [])

    # Summarize titles and tournaments observed
    titles_seen: dict[str, str] = {}
    tournaments_seen: dict[str, str] = {}
    valorant_series: list[dict[str, Any]] = []

    for edge in edges_desc:
        node = edge.get("node", {})
        title = node.get("title") or {}
        if title.get("id"):
            titles_seen[str(title["id"])] = str(title.get("name", ""))
        tournament = node.get("tournament") or {}
        if tournament.get("id"):
            tournaments_seen[str(tournament["id"])] = str(tournament.get("name", ""))
        if "valorant" in str(title.get("name", "")).lower():
            valorant_series.append(node)

    results["central_data"] = {
        "total_count": total_count,
        "pagination_verified": second_page_count > 0,
        "second_page_sample_size": second_page_count,
        "titles_observed": titles_seen,
        "tournaments_observed": tournaments_seen,
        "earliest_series_sample": [
            {
                "id": e.get("node", {}).get("id"),
                "startTimeScheduled": e.get("node", {}).get("startTimeScheduled"),
                "title": e.get("node", {}).get("title"),
                "tournament": e.get("node", {}).get("tournament"),
            }
            for e in edges_asc[:3]
        ],
        "latest_series_sample": [
            {
                "id": e.get("node", {}).get("id"),
                "startTimeScheduled": e.get("node", {}).get("startTimeScheduled"),
                "title": e.get("node", {}).get("title"),
                "tournament": e.get("node", {}).get("tournament"),
                "teams": e.get("node", {}).get("teams"),
            }
            for e in edges_desc[:5]
        ],
    }

    # 4. Select a series ID (prefer VALORANT if present, else first available)
    candidate_series = valorant_series[0] if valorant_series else (
        edges_desc[0].get("node") if edges_desc else None
    )

    if candidate_series and candidate_series.get("id"):
        series_id = str(candidate_series["id"])
        results["series_state"]["selected_series_id"] = series_id
        results["series_state"]["selected_series_title"] = candidate_series.get("title")

        try:
            rich_state = await client.execute_query(
                SERIES_STATE_URL,
                SERIES_STATE_RICH_QUERY,
                variables={"seriesId": series_id},
            )
            results["series_state"]["rich_query_supported"] = True
            results["series_state"]["sample"] = rich_state.get("seriesState")
        except GRIDClientError as exc:
            results["series_state"]["rich_query_supported"] = False
            results["errors"].append(f"Rich Series State query failed: {exc}")
            try:
                minimal_state = await client.execute_query(
                    SERIES_STATE_URL,
                    SERIES_STATE_MINIMAL_QUERY,
                    variables={"seriesId": series_id},
                )
                results["series_state"]["minimal_query_supported"] = True
                results["series_state"]["sample"] = minimal_state.get("seriesState")
            except GRIDClientError as min_exc:
                results["series_state"]["minimal_query_supported"] = False
                results["errors"].append(f"Minimal Series State query failed: {min_exc}")

    return results


def main() -> None:
    data = asyncio.run(run_discovery())
    SAMPLE_OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    SAMPLE_OUTPUT_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"Discovery complete. Sanitized sample saved to: {SAMPLE_OUTPUT_PATH}")


if __name__ == "__main__":
    main()
