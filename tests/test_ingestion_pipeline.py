import asyncio
import json
from datetime import UTC, datetime

import httpx
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.models import (
    Base,
    Game,
    GameTeamResult,
    PlayerGameAppearance,
    Series,
    SeriesTeam,
)
from ingestion.pipeline import generate_date_windows, run_ingestion
from ingestion.sources.grid import CENTRAL_DATA_URL, GRIDClient


def _make_in_memory_db() -> Session:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return Session(engine)


def test_generate_date_windows_overlap() -> None:
    start = datetime(2026, 1, 1, tzinfo=UTC)
    end = datetime(2026, 1, 20, tzinfo=UTC)
    windows = generate_date_windows(start, end, window_days=10, overlap_days=2)
    assert len(windows) >= 2
    # Second window starts before first window ends (overlap)
    assert windows[1][0] < windows[0][1]


def test_run_ingestion_deduplicates_and_is_idempotent() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if str(request.url) == CENTRAL_DATA_URL:
            return httpx.Response(
                200,
                json={
                    "data": {
                        "allSeries": {
                            "pageInfo": {"hasNextPage": False, "endCursor": None},
                            "edges": [
                                {
                                    "node": {
                                        "id": "1001",
                                        "startTimeScheduled": "2026-03-01T12:00:00Z",
                                        "title": {"id": "6", "name": "Valorant"},
                                        "tournament": {"id": "t1", "name": "VCT Americas"},
                                    }
                                },
                                {
                                    "node": {
                                        "id": "1002",
                                        "startTimeScheduled": "2026-03-01T14:00:00Z",
                                        "title": {"id": "6", "name": "Valorant"},
                                        "tournament": {"id": "t99", "name": "GRID-TEST"},
                                    }
                                },
                            ],
                        }
                    }
                },
            )

        body = json.loads(request.content.decode("utf-8"))
        assert body["variables"]["seriesId"] == "1001"
        return httpx.Response(
            200,
            json={
                "data": {
                    "seriesState": {
                        "id": "1001",
                        "started": True,
                        "finished": True,
                        "valid": True,
                        "teams": [
                            {"id": "team-a", "name": "Team A", "won": True, "score": 2, "kills": 30, "deaths": 20},
                            {"id": "team-b", "name": "Team B", "won": False, "score": 0, "kills": 20, "deaths": 30},
                        ],
                        "games": [
                            {
                                "id": "game-1",
                                "sequenceNumber": 1,
                                "finished": True,
                                "map": {"name": "Ascent"},
                                "teams": [
                                    {
                                        "id": "team-a",
                                        "name": "Team A",
                                        "won": True,
                                        "score": 13,
                                        "players": [
                                            {
                                                "id": "p-1",
                                                "name": "PlayerOne",
                                                "character": {"id": "c-jett", "name": "Jett"},
                                            }
                                        ],
                                    },
                                    {
                                        "id": "team-b",
                                        "name": "Team B",
                                        "won": False,
                                        "score": 7,
                                        "players": [],
                                    },
                                ],
                            }
                        ],
                    }
                }
            },
        )

    db = _make_in_memory_db()
    client = GRIDClient(api_key="test-key", transport=httpx.MockTransport(handler))
    start = datetime(2026, 3, 1, tzinfo=UTC)
    end = datetime(2026, 3, 5, tzinfo=UTC)

    # First run: 1 inserted, 1 skipped (GRID-TEST)
    stats1 = asyncio.run(run_ingestion(db, client, start, end))
    assert stats1.inserted == 1
    assert stats1.updated == 0
    assert stats1.skipped == 1
    assert stats1.failed == 0

    # Verify DB relationships and map_wins vs round_score separation
    series = db.scalar(select(Series).where(Series.grid_series_id == "1001"))
    assert series is not None
    assert series.ingestion_status == "completed"
    st = db.scalar(select(SeriesTeam).where(SeriesTeam.series_id == series.id, SeriesTeam.won.is_(True)))
    assert st is not None and st.map_wins == 2

    game = db.scalar(select(Game).where(Game.grid_game_id == "game-1"))
    assert game is not None and game.map_name == "Ascent"
    gtr = db.scalar(select(GameTeamResult).where(GameTeamResult.game_id == game.id, GameTeamResult.won.is_(True)))
    assert gtr is not None and gtr.round_score == 13

    pga = db.scalar(select(PlayerGameAppearance).where(PlayerGameAppearance.game_id == game.id))
    assert pga is not None and pga.agent_name == "Jett"

    # Second run (unchanged): 0 inserted, 0 updated, 2 skipped
    stats2 = asyncio.run(run_ingestion(db, client, start, end))
    assert stats2.inserted == 0
    assert stats2.updated == 0
    assert stats2.skipped == 2
    assert stats2.failed == 0


def test_run_ingestion_updates_when_source_changes() -> None:
    round_score_value = 7

    def handler(request: httpx.Request) -> httpx.Response:
        if str(request.url) == CENTRAL_DATA_URL:
            return httpx.Response(
                200,
                json={
                    "data": {
                        "allSeries": {
                            "pageInfo": {"hasNextPage": False, "endCursor": None},
                            "edges": [
                                {
                                    "node": {
                                        "id": "2001",
                                        "startTimeScheduled": "2026-03-01T12:00:00Z",
                                        "title": {"id": "6", "name": "Valorant"},
                                        "tournament": {"id": "t1", "name": "VCT Americas"},
                                    }
                                }
                            ],
                        }
                    }
                },
            )

        return httpx.Response(
            200,
            json={
                "data": {
                    "seriesState": {
                        "id": "2001",
                        "started": True,
                        "finished": True,
                        "valid": True,
                        "teams": [],
                        "games": [
                            {
                                "id": "game-2001-1",
                                "sequenceNumber": 1,
                                "finished": True,
                                "map": {"name": "Haven"},
                                "teams": [
                                    {
                                        "id": "team-a",
                                        "name": "Team A",
                                        "won": False,
                                        "score": round_score_value,
                                        "players": [],
                                    }
                                ],
                            }
                        ],
                    }
                }
            },
        )

    db = _make_in_memory_db()
    client = GRIDClient(api_key="test-key", transport=httpx.MockTransport(handler))
    start = datetime(2026, 3, 1, tzinfo=UTC)
    end = datetime(2026, 3, 5, tzinfo=UTC)

    s1 = asyncio.run(run_ingestion(db, client, start, end))
    assert (s1.inserted, s1.updated, s1.skipped) == (1, 0, 0)

    # Change source data
    round_score_value = 11
    s2 = asyncio.run(run_ingestion(db, client, start, end))
    assert (s2.inserted, s2.updated, s2.skipped) == (0, 1, 0)

    # Repeat unchanged
    s3 = asyncio.run(run_ingestion(db, client, start, end))
    assert (s3.inserted, s3.updated, s3.skipped) == (0, 0, 1)
