"""Incremental Series State Schema Explorer for GRID x Riot Open Access.

Selects a completed VALORANT series from Central Data, verifies minimal
seriesState access, and incrementally probes candidate fields to build an
exact inventory of supported vs. unsupported fields.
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
OUTPUT_PATH = REPO_ROOT / "data" / "samples" / "series_state_exploration.json"

FIND_PAST_VALORANT_SERIES_QUERY = """
query FindPastValorantSeries($first: Int!) {
  allSeries(
    first: $first
    orderBy: StartTimeScheduled
    orderDirection: ASC
    filter: { titleId: 6 }
  ) {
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
      }
    }
  }
}
""".strip()

MINIMAL_STATE_QUERY = """
query MinimalSeriesState($seriesId: ID!) {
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

# Incremental field probes: (label, GraphQL query template with $seriesId)
FIELD_PROBES: list[tuple[str, str]] = [
    (
        "series.format",
        "query($seriesId: ID!) { seriesState(id: $seriesId) { id format { name bestOf } } }",
    ),
    (
        "series.teams.id_score_kills_deaths",
        "query($seriesId: ID!) { seriesState(id: $seriesId) { id teams { id name won score kills deaths } } }",
    ),
    (
        "series.teams.players_basic",
        "query($seriesId: ID!) { seriesState(id: $seriesId) { id teams { name players { id name } } } }",
    ),
    (
        "series.games.id_map",
        "query($seriesId: ID!) { seriesState(id: $seriesId) { id games { id sequenceNumber finished map { name } } } }",
    ),
    (
        "series.games.teams_basic",
        "query($seriesId: ID!) { seriesState(id: $seriesId) { id games { sequenceNumber teams { id name won score } } } }",
    ),
    (
        "series.games.teams.players_stats",
        "query($seriesId: ID!) { seriesState(id: $seriesId) { id games { sequenceNumber teams { name players { id name kills deaths assists } } } } }",
    ),
    (
        "series.games.teams.players.character",
        "query($seriesId: ID!) { seriesState(id: $seriesId) { id games { sequenceNumber teams { name players { id name character { id name } } } } } }",
    ),
    (
        "series.games.segments_basic",
        "query($seriesId: ID!) { seriesState(id: $seriesId) { id games { sequenceNumber segments { id type sequenceNumber finished } } } }",
    ),
]


async def explore() -> dict[str, Any]:
    client = GRIDClient()
    report: dict[str, Any] = {
        "retrieved_at_utc": datetime.now(UTC).isoformat(),
        "selected_series": None,
        "minimal_state": None,
        "field_probes": {},
        "full_supported_sample": None,
    }

    # 1. Find a completed past VALORANT series
    past_resp = await client.execute_query(
        CENTRAL_DATA_URL,
        FIND_PAST_VALORANT_SERIES_QUERY,
        variables={"first": 10},
    )
    edges = past_resp.get("allSeries", {}).get("edges", [])

    selected_node: dict[str, Any] | None = None
    minimal_state: dict[str, Any] | None = None

    for edge in edges:
        node = edge.get("node", {})
        sid = node.get("id")
        if not sid:
            continue
        try:
            state_resp = await client.execute_query(
                SERIES_STATE_URL,
                MINIMAL_STATE_QUERY,
                variables={"seriesId": str(sid)},
            )
            state = state_resp.get("seriesState")
            if state and state.get("finished") is True:
                selected_node = node
                minimal_state = state
                break
        except GRIDClientError:
            continue

    if not selected_node or not minimal_state:
        report["error"] = "No completed VALORANT series with accessible seriesState found in sample."
        return report

    series_id = str(selected_node["id"])
    report["selected_series"] = selected_node
    report["minimal_state"] = minimal_state

    # 2. Incrementally probe each field/structure
    for label, query in FIELD_PROBES:
        try:
            data = await client.execute_query(
                SERIES_STATE_URL,
                query,
                variables={"seriesId": series_id},
            )
            report["field_probes"][label] = {
                "supported": True,
                "sample": data.get("seriesState"),
            }
        except GRIDClientError as exc:
            report["field_probes"][label] = {
                "supported": False,
                "error": str(exc),
            }

    return report


def main() -> None:
    data = asyncio.run(explore())
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"Exploration complete. Saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
