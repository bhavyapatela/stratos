from datetime import UTC, datetime

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from analytics.meta.service import MetaAnalyticsService, MetaFilter
from app.db.models import (
    Base,
    Competition,
    Game,
    GameTeamResult,
    Player,
    PlayerGameAppearance,
    Series,
    Team,
)


def _seed_fixture_db() -> Session:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    db = Session(engine)

    comp = Competition(grid_tournament_id="t1", name="VCT Americas")
    team_a = Team(grid_team_id="ta", name="Team A")
    team_b = Team(grid_team_id="tb", name="Team B")
    db.add_all([comp, team_a, team_b])
    db.flush()

    players_a = [Player(grid_player_id=f"pa{i}", name=f"PA{i}") for i in range(5)]
    players_b = [Player(grid_player_id=f"pb{i}", name=f"PB{i}") for i in range(5)]
    db.add_all(players_a + players_b)
    db.flush()

    # Series 1: finished & valid (included in default scope)
    s1 = Series(
        grid_series_id="s1",
        competition_id=comp.id,
        start_time_scheduled=datetime(2026, 1, 10, tzinfo=UTC),
        started=True,
        finished=True,
        valid=True,
        ingestion_status="completed",
    )
    # Series 2: finished but invalid (excluded in default scope)
    s2 = Series(
        grid_series_id="s2",
        competition_id=comp.id,
        start_time_scheduled=datetime(2026, 1, 15, tzinfo=UTC),
        started=True,
        finished=True,
        valid=False,
        ingestion_status="completed",
    )
    db.add_all([s1, s2])
    db.flush()

    g1 = Game(grid_game_id="g1", series_id=s1.id, sequence_number=1, map_name="Ascent", finished=True)
    g2 = Game(grid_game_id="g2", series_id=s2.id, sequence_number=1, map_name="Bind", finished=True)
    db.add_all([g1, g2])
    db.flush()

    db.add_all([
        GameTeamResult(game_id=g1.id, team_id=team_a.id, won=True, round_score=13),
        GameTeamResult(game_id=g1.id, team_id=team_b.id, won=False, round_score=7),
        GameTeamResult(game_id=g2.id, team_id=team_a.id, won=True, round_score=13),
    ])

    agents_a = ["Jett", "Sova", "Omen", "Killjoy", "KAY/O"]
    agents_b = ["Jett", "Sova", "Omen", "Cypher", None]  # 1 NULL agent
    for p, ag in zip(players_a, agents_a, strict=True):
        db.add(PlayerGameAppearance(game_id=g1.id, team_id=team_a.id, player_id=p.id, agent_name=ag))
    for p, ag in zip(players_b, agents_b, strict=True):
        db.add(PlayerGameAppearance(game_id=g1.id, team_id=team_b.id, player_id=p.id, agent_name=ag))

    db.commit()
    return db


def test_scope_summary_and_agent_frequency() -> None:
    db = _seed_fixture_db()
    svc = MetaAnalyticsService(db)

    res = svc.get_agent_frequency()
    summary = res["summary"]
    assert summary["eligible_series"] == 1
    assert summary["excluded_series"] == 1
    assert summary["eligible_team_games"] == 2
    assert summary["non_null_agent_appearances"] == 9
    assert summary["null_agent_appearances"] == 1

    jett = next(a for a in res["agents"] if a["agent_name"] == "Jett")
    assert jett["appearances"] == 2
    assert jett["appearance_share_pct"] == round((2 / 9) * 100, 2)
    assert jett["team_games_picked"] == 2
    assert jett["pick_rate_pct"] == 100.0


def test_compositions_exclude_incomplete_team_games() -> None:
    db = _seed_fixture_db()
    svc = MetaAnalyticsService(db)

    comps = svc.get_agent_compositions()
    assert comps["total_complete_team_games"] == 1
    assert comps["excluded_incomplete_team_games"] == 1
    assert len(comps["compositions"]) == 1
    assert comps["compositions"][0]["map_name"] == "Ascent"


def test_map_popularity_and_team_preferences() -> None:
    db = _seed_fixture_db()
    svc = MetaAnalyticsService(db)

    maps = svc.get_map_popularity()
    assert maps["total_games"] == 1
    assert maps["maps"][0]["map_name"] == "Ascent"
    assert maps["maps"][0]["popularity_pct"] == 100.0

    # Scope="all" includes s2 (Bind)
    maps_all = svc.get_map_popularity(MetaFilter(scope="all"))
    assert maps_all["total_games"] == 2

    prefs = svc.get_team_agent_preferences()
    assert len(prefs["teams"]) == 2
