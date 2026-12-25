"""Date-windowed, idempotent GRID VCT ingestion pipeline."""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import (
    Competition,
    Game,
    GameTeamResult,
    Player,
    PlayerGameAppearance,
    Series,
    SeriesTeam,
    Team,
)
from ingestion.sources.grid import (
    CENTRAL_DATA_URL,
    SERIES_STATE_URL,
    GRIDClient,
    GRIDClientError,
)

logger = logging.getLogger(__name__)

CENTRAL_WINDOW_QUERY = """
query CentralWindowSeries($first: Int!, $after: String, $gte: String!, $lte: String!) {
  allSeries(
    first: $first
    after: $after
    orderBy: StartTimeScheduled
    orderDirection: ASC
    filter: {
      titleId: 6
      startTimeScheduled: { gte: $gte, lte: $lte }
    }
  ) {
    pageInfo {
      hasNextPage
      endCursor
    }
    totalCount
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

SERIES_STATE_QUERY = """
query IngestSeriesState($seriesId: ID!) {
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


@dataclass
class IngestionStats:
    """Tracks exact outcome counts for an ingestion run."""

    inserted: int = 0
    updated: int = 0
    skipped: int = 0
    failed: int = 0
    errors: list[str] = field(default_factory=list)


def generate_date_windows(
    start_date: datetime,
    end_date: datetime,
    window_days: int = 14,
    overlap_days: int = 1,
) -> list[tuple[datetime, datetime]]:
    """Split a date range into overlapping windows to stay under GRID's 1,000-series cursor limit."""
    windows: list[tuple[datetime, datetime]] = []
    cursor = start_date
    step = timedelta(days=max(1, window_days - overlap_days))
    span = timedelta(days=window_days)

    while cursor < end_date:
        window_end = min(cursor + span, end_date)
        windows.append((cursor, window_end))
        if window_end >= end_date:
            break
        cursor += step
    return windows


async def execute_with_retry(
    client: GRIDClient,
    url: str,
    query: str,
    variables: dict[str, Any],
    max_retries: int = 3,
    base_delay: float = 0.5,
) -> dict[str, Any]:
    """Execute a GraphQL query with exponential backoff retries."""
    last_exc: Exception | None = None
    for attempt in range(max_retries):
        try:
            return await client.execute_query(url, query, variables=variables)
        except GRIDClientError as exc:
            last_exc = exc
            if attempt < max_retries - 1:
                await asyncio.sleep(base_delay * (2**attempt))
    raise GRIDClientError(f"Failed after {max_retries} attempts: {last_exc}")


async def _fetch_window_recursive(
    client: GRIDClient,
    w_start: datetime,
    w_end: datetime,
    page_size: int,
    seen_ids: set[str],
    results: list[dict[str, Any]],
    max_series: int | None,
) -> None:
    """Fetch a date window, auto-subdividing if totalCount approaches 1,000."""
    after: str | None = None
    first_page = True
    while True:
        resp = await execute_with_retry(
            client,
            CENTRAL_DATA_URL,
            CENTRAL_WINDOW_QUERY,
            variables={
                "first": page_size,
                "after": after,
                "gte": w_start.isoformat(),
                "lte": w_end.isoformat(),
            },
        )
        all_series = resp.get("allSeries", {})
        total_count = all_series.get("totalCount") or 0

        if first_page and total_count >= 900 and (w_end - w_start) > timedelta(hours=1):
            mid = w_start + (w_end - w_start) / 2
            await _fetch_window_recursive(client, w_start, mid, page_size, seen_ids, results, max_series)
            if max_series and len(results) >= max_series:
                return
            await _fetch_window_recursive(client, mid, w_end, page_size, seen_ids, results, max_series)
            return

        first_page = False
        for edge in all_series.get("edges", []):
            node = edge.get("node")
            if not node or not node.get("id"):
                continue
            sid = str(node["id"])
            if sid in seen_ids:
                continue
            seen_ids.add(sid)
            results.append(node)
            if max_series and len(results) >= max_series:
                return

        page_info = all_series.get("pageInfo", {})
        if not page_info.get("hasNextPage") or not page_info.get("endCursor"):
            break
        after = page_info["endCursor"]
        await asyncio.sleep(0.1)


async def fetch_central_series_windowed(
    client: GRIDClient,
    start_date: datetime,
    end_date: datetime,
    window_days: int = 14,
    overlap_days: int = 1,
    page_size: int = 50,
    max_series: int | None = None,
) -> list[dict[str, Any]]:
    """Fetch deduplicated VALORANT series across overlapping date windows."""
    windows = generate_date_windows(start_date, end_date, window_days, overlap_days)
    seen_ids: set[str] = set()
    results: list[dict[str, Any]] = []

    for w_start, w_end in windows:
        await _fetch_window_recursive(
            client, w_start, w_end, page_size, seen_ids, results, max_series
        )
        if max_series and len(results) >= max_series:
            return results

    return results


def _get_or_create_competition(
    db: Session, grid_tournament_id: str, name: str
) -> Competition:
    comp = db.scalar(
        select(Competition).where(Competition.grid_tournament_id == grid_tournament_id)
    )
    if comp is None:
        comp = Competition(grid_tournament_id=grid_tournament_id, name=name, category=None)
        db.add(comp)
        db.flush()
    elif comp.name != name:
        comp.name = name
    return comp


def _get_or_create_team(db: Session, grid_team_id: str, name: str) -> Team:
    team = db.scalar(select(Team).where(Team.grid_team_id == grid_team_id))
    if team is None:
        team = Team(grid_team_id=grid_team_id, name=name)
        db.add(team)
        db.flush()
    elif team.name != name:
        team.name = name
    return team


def _get_or_create_player(db: Session, grid_player_id: str, name: str) -> Player:
    player = db.scalar(select(Player).where(Player.grid_player_id == grid_player_id))
    if player is None:
        player = Player(grid_player_id=grid_player_id, name=name)
        db.add(player)
        db.flush()
    elif player.name != name:
        player.name = name
    return player


def upsert_series_and_state(
    db: Session,
    central_node: dict[str, Any],
    state: dict[str, Any] | None,
    retrieved_at: datetime,
) -> str:
    """Idempotently upsert a Series and its SeriesState into PostgreSQL.

    Returns: "inserted", "updated", or "skipped".
    """
    tournament = central_node.get("tournament") or {}
    t_id = str(tournament.get("id") or "")
    t_name = str(tournament.get("name") or "")
    if not t_id or "GRID-TEST" in t_name.upper():
        return "skipped"

    comp = _get_or_create_competition(db, t_id, t_name)
    grid_series_id = str(central_node["id"])
    ts_raw = central_node.get("startTimeScheduled")
    scheduled_dt = (
        datetime.fromisoformat(ts_raw.replace("Z", "+00:00")) if ts_raw else None
    )

    series = db.scalar(select(Series).where(Series.grid_series_id == grid_series_id))
    is_new = series is None
    if series is None:
        series = Series(
            grid_series_id=grid_series_id,
            competition_id=comp.id,
            title_id=str((central_node.get("title") or {}).get("id") or "6"),
            start_time_scheduled=scheduled_dt,
            ingestion_status="pending",
        )
        db.add(series)
        db.flush()

    if state is None:
        if is_new:
            series.ingestion_status = "skipped"
            series.retrieved_at = retrieved_at
            return "inserted"
        return "skipped"

    changed = False
    new_started = state.get("started")
    new_finished = state.get("finished")
    new_valid = state.get("valid")
    new_status = "completed" if new_finished else "pending"

    if (
        series.started != new_started
        or series.finished != new_finished
        or series.valid != new_valid
        or series.ingestion_status != new_status
    ):
        series.started = new_started
        series.finished = new_finished
        series.valid = new_valid
        series.ingestion_status = new_status
        changed = True

    # Upsert series-level team results (map wins)
    for t_data in state.get("teams") or []:
        if not t_data.get("id"):
            continue
        team = _get_or_create_team(db, str(t_data["id"]), str(t_data.get("name") or ""))
        st = db.scalar(
            select(SeriesTeam).where(
                SeriesTeam.series_id == series.id, SeriesTeam.team_id == team.id
            )
        )
        if st is None:
            st = SeriesTeam(
                series_id=series.id,
                team_id=team.id,
                won=t_data.get("won"),
                map_wins=t_data.get("score"),
                kills=t_data.get("kills"),
                deaths=t_data.get("deaths"),
            )
            db.add(st)
            changed = True
        else:
            if (
                st.won != t_data.get("won")
                or st.map_wins != t_data.get("score")
                or st.kills != t_data.get("kills")
                or st.deaths != t_data.get("deaths")
            ):
                st.won = t_data.get("won")
                st.map_wins = t_data.get("score")
                st.kills = t_data.get("kills")
                st.deaths = t_data.get("deaths")
                changed = True

    # Upsert games, game-team round scores, and player-game appearances
    for g_data in state.get("games") or []:
        if not g_data.get("id"):
            continue
        grid_game_id = str(g_data["id"])
        game = db.scalar(select(Game).where(Game.grid_game_id == grid_game_id))
        new_map_name = (g_data.get("map") or {}).get("name")
        new_game_finished = g_data.get("finished")
        if game is None:
            game = Game(
                grid_game_id=grid_game_id,
                series_id=series.id,
                sequence_number=int(g_data.get("sequenceNumber") or 0),
                map_name=new_map_name,
                finished=new_game_finished,
            )
            db.add(game)
            db.flush()
            changed = True
        elif game.map_name != new_map_name or game.finished != new_game_finished:
            game.map_name = new_map_name
            game.finished = new_game_finished
            changed = True

        for gt_data in g_data.get("teams") or []:
            if not gt_data.get("id"):
                continue
            team = _get_or_create_team(
                db, str(gt_data["id"]), str(gt_data.get("name") or "")
            )
            gtr = db.scalar(
                select(GameTeamResult).where(
                    GameTeamResult.game_id == game.id, GameTeamResult.team_id == team.id
                )
            )
            if gtr is None:
                gtr = GameTeamResult(
                    game_id=game.id,
                    team_id=team.id,
                    won=gt_data.get("won"),
                    round_score=gt_data.get("score"),
                )
                db.add(gtr)
                changed = True
            elif gtr.won != gt_data.get("won") or gtr.round_score != gt_data.get("score"):
                gtr.won = gt_data.get("won")
                gtr.round_score = gt_data.get("score")
                changed = True

            for p_data in gt_data.get("players") or []:
                if not p_data.get("id"):
                    continue
                player = _get_or_create_player(
                    db, str(p_data["id"]), str(p_data.get("name") or "")
                )
                char = p_data.get("character") or {}
                new_char_id = str(char["id"]) if char.get("id") else None
                new_agent_name = char.get("name")
                pga = db.scalar(
                    select(PlayerGameAppearance).where(
                        PlayerGameAppearance.game_id == game.id,
                        PlayerGameAppearance.player_id == player.id,
                    )
                )
                if pga is None:
                    pga = PlayerGameAppearance(
                        game_id=game.id,
                        team_id=team.id,
                        player_id=player.id,
                        grid_character_id=new_char_id,
                        agent_name=new_agent_name,
                    )
                    db.add(pga)
                    changed = True
                elif (
                    pga.team_id != team.id
                    or pga.grid_character_id != new_char_id
                    or pga.agent_name != new_agent_name
                ):
                    pga.team_id = team.id
                    pga.grid_character_id = new_char_id
                    pga.agent_name = new_agent_name
                    changed = True

    if is_new or changed:
        series.retrieved_at = retrieved_at

    if is_new:
        return "inserted"
    return "updated" if changed else "skipped"


async def run_ingestion(
    db: Session,
    client: GRIDClient,
    start_date: datetime,
    end_date: datetime,
    max_series: int | None = None,
    concurrency: int = 3,
) -> IngestionStats:
    """Run bounded, resumable ingestion from GRID into PostgreSQL."""
    stats = IngestionStats()
    now_utc = datetime.now(UTC)

    nodes = await fetch_central_series_windowed(
        client,
        start_date=start_date,
        end_date=end_date,
        max_series=max_series,
    )

    semaphore = asyncio.Semaphore(concurrency)

    async def _fetch_state(node: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any] | None, str | None]:
        sid = str(node["id"])
        t_name = str((node.get("tournament") or {}).get("name") or "")
        if "GRID-TEST" in t_name.upper():
            return node, None, "skipped"

        ts_raw = node.get("startTimeScheduled")
        if ts_raw:
            dt = datetime.fromisoformat(ts_raw.replace("Z", "+00:00"))
            if dt > now_utc:
                return node, None, "skipped"

        async with semaphore:
            try:
                resp = await execute_with_retry(
                    client,
                    SERIES_STATE_URL,
                    SERIES_STATE_QUERY,
                    variables={"seriesId": sid},
                )
                return node, resp.get("seriesState"), None
            except GRIDClientError as exc:
                return node, None, f"failed:{exc}"

    fetched = await asyncio.gather(*[_fetch_state(n) for n in nodes])
    retrieved_at = datetime.now(UTC)

    for node, state, err in fetched:
        if err == "skipped":
            stats.skipped += 1
            continue
        if err and err.startswith("failed:"):
            stats.failed += 1
            stats.errors.append(f"Series {node.get('id')}: {err}")
            continue

        outcome = upsert_series_and_state(db, node, state, retrieved_at)
        if outcome == "inserted":
            stats.inserted += 1
        elif outcome == "updated":
            stats.updated += 1
        else:
            stats.skipped += 1

    db.commit()
    return stats
