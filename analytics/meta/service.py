"""Descriptive Agent & Map Meta Analytics Service (SQLAlchemy-based).

Provides reproducible, non-causal descriptive metrics with explicit
denominators, sample sizes, and missing-data reporting.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Literal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models import (
    Game,
    GameTeamResult,
    PlayerGameAppearance,
    Series,
    Team,
)

ScopeType = Literal["all", "finished", "finished_and_valid"]


@dataclass(frozen=True)
class MetaFilter:
    """Common filter criteria for meta analytics queries."""

    start_date: datetime | None = None
    end_date: datetime | None = None
    competition_ids: list[int] | None = None
    scope: ScopeType = "finished_and_valid"


def _apply_series_filters(stmt: Any, filters: MetaFilter) -> Any:
    if filters.scope == "finished":
        stmt = stmt.where(Series.finished.is_(True))
    elif filters.scope == "finished_and_valid":
        stmt = stmt.where(Series.finished.is_(True), Series.valid.is_(True))

    if filters.start_date is not None:
        stmt = stmt.where(Series.start_time_scheduled >= filters.start_date)
    if filters.end_date is not None:
        stmt = stmt.where(Series.start_time_scheduled <= filters.end_date)
    if filters.competition_ids:
        stmt = stmt.where(Series.competition_id.in_(filters.competition_ids))
    return stmt


class MetaAnalyticsService:
    """Reproducible SQLAlchemy analytics service for Agent & Map Meta."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_scope_summary(self, filters: MetaFilter | None = None) -> dict[str, Any]:
        """Return exact counts of eligible vs. excluded records and NULL coverage."""
        f = filters or MetaFilter()

        total_series = self.db.scalar(select(func.count(Series.id))) or 0
        eligible_series_stmt = _apply_series_filters(select(func.count(Series.id)), f)
        eligible_series = self.db.scalar(eligible_series_stmt) or 0

        eligible_games_stmt = _apply_series_filters(
            select(func.count(Game.id)).join(Series, Game.series_id == Series.id), f
        )
        eligible_games = self.db.scalar(eligible_games_stmt) or 0

        eligible_tg_stmt = _apply_series_filters(
            select(func.count(GameTeamResult.id))
            .join(Game, GameTeamResult.game_id == Game.id)
            .join(Series, Game.series_id == Series.id),
            f,
        )
        eligible_team_games = self.db.scalar(eligible_tg_stmt) or 0

        total_app_stmt = _apply_series_filters(
            select(func.count(PlayerGameAppearance.id))
            .join(Game, PlayerGameAppearance.game_id == Game.id)
            .join(Series, Game.series_id == Series.id),
            f,
        )
        total_appearances = self.db.scalar(total_app_stmt) or 0

        null_app_stmt = _apply_series_filters(
            select(func.count(PlayerGameAppearance.id))
            .join(Game, PlayerGameAppearance.game_id == Game.id)
            .join(Series, Game.series_id == Series.id)
            .where(PlayerGameAppearance.agent_name.is_(None)),
            f,
        )
        null_agent_appearances = self.db.scalar(null_app_stmt) or 0

        return {
            "scope": f.scope,
            "total_series_in_db": total_series,
            "eligible_series": eligible_series,
            "excluded_series": total_series - eligible_series,
            "eligible_games": eligible_games,
            "eligible_team_games": eligible_team_games,
            "total_appearances": total_appearances,
            "non_null_agent_appearances": total_appearances - null_agent_appearances,
            "null_agent_appearances": null_agent_appearances,
        }

    def get_agent_frequency(self, filters: MetaFilter | None = None) -> dict[str, Any]:
        """Compute overall agent appearance share and team-game pick rate."""
        f = filters or MetaFilter()
        summary = self.get_scope_summary(f)
        denom_appearances = summary["non_null_agent_appearances"]
        denom_team_games = summary["eligible_team_games"]

        stmt = _apply_series_filters(
            select(
                PlayerGameAppearance.agent_name,
                func.count(PlayerGameAppearance.id).label("appearances"),
                func.count(
                    func.distinct(
                        func.concat(
                            PlayerGameAppearance.game_id,
                            "-",
                            PlayerGameAppearance.team_id,
                        )
                    )
                ).label("team_games_picked"),
            )
            .join(Game, PlayerGameAppearance.game_id == Game.id)
            .join(Series, Game.series_id == Series.id)
            .where(PlayerGameAppearance.agent_name.is_not(None))
            .group_by(PlayerGameAppearance.agent_name),
            f,
        )
        rows = self.db.execute(stmt).all()

        agents = []
        for agent_name, appearances, team_games_picked in rows:
            app_share = (
                round((appearances / denom_appearances) * 100, 2)
                if denom_appearances > 0
                else 0.0
            )
            pick_rate = (
                round((team_games_picked / denom_team_games) * 100, 2)
                if denom_team_games > 0
                else 0.0
            )
            agents.append(
                {
                    "agent_name": agent_name,
                    "appearances": appearances,
                    "appearance_share_pct": app_share,
                    "team_games_picked": team_games_picked,
                    "pick_rate_pct": pick_rate,
                }
            )

        agents.sort(key=lambda x: (-x["appearances"], x["agent_name"]))
        return {"summary": summary, "agents": agents}

    def get_map_popularity(self, filters: MetaFilter | None = None) -> dict[str, Any]:
        """Compute map popularity separately from agent pick rates."""
        f = filters or MetaFilter()
        stmt = _apply_series_filters(
            select(Game.map_name, func.count(Game.id).label("game_count"))
            .join(Series, Game.series_id == Series.id)
            .where(Game.map_name.is_not(None))
            .group_by(Game.map_name),
            f,
        )
        rows = self.db.execute(stmt).all()
        total_games = sum(r.game_count for r in rows)

        maps = [
            {
                "map_name": r.map_name,
                "game_count": r.game_count,
                "popularity_pct": (
                    round((r.game_count / total_games) * 100, 2)
                    if total_games > 0
                    else 0.0
                ),
            }
            for r in sorted(rows, key=lambda x: (-x.game_count, x.map_name))
        ]
        return {"total_games": total_games, "maps": maps}

    def get_agent_pick_rate_by_map(
        self,
        filters: MetaFilter | None = None,
        map_name: str | None = None,
    ) -> dict[str, Any]:
        """Compute agent pick rate and appearance share per map."""
        f = filters or MetaFilter()

        tg_stmt = _apply_series_filters(
            select(Game.map_name, func.count(GameTeamResult.id).label("team_games"))
            .join(Game, GameTeamResult.game_id == Game.id)
            .join(Series, Game.series_id == Series.id)
            .where(Game.map_name.is_not(None))
            .group_by(Game.map_name),
            f,
        )
        if map_name:
            tg_stmt = tg_stmt.where(Game.map_name == map_name)
        tg_by_map = {r.map_name: r.team_games for r in self.db.execute(tg_stmt).all()}

        app_stmt = _apply_series_filters(
            select(
                Game.map_name,
                PlayerGameAppearance.agent_name,
                func.count(PlayerGameAppearance.id).label("appearances"),
                func.count(
                    func.distinct(
                        func.concat(
                            PlayerGameAppearance.game_id,
                            "-",
                            PlayerGameAppearance.team_id,
                        )
                    )
                ).label("team_games_picked"),
            )
            .join(Game, PlayerGameAppearance.game_id == Game.id)
            .join(Series, Game.series_id == Series.id)
            .where(
                Game.map_name.is_not(None),
                PlayerGameAppearance.agent_name.is_not(None),
            )
            .group_by(Game.map_name, PlayerGameAppearance.agent_name),
            f,
        )
        if map_name:
            app_stmt = app_stmt.where(Game.map_name == map_name)

        by_map: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for m_name, a_name, apps, tg_picked in self.db.execute(app_stmt).all():
            denom_tg = tg_by_map.get(m_name, 0)
            by_map[m_name].append(
                {
                    "agent_name": a_name,
                    "appearances": apps,
                    "team_games_picked": tg_picked,
                    "pick_rate_pct": (
                        round((tg_picked / denom_tg) * 100, 2) if denom_tg > 0 else 0.0
                    ),
                }
            )

        result_maps = {}
        for m_name, items in sorted(by_map.items()):
            items.sort(key=lambda x: (-x["team_games_picked"], x["agent_name"]))
            result_maps[m_name] = {
                "eligible_team_games": tg_by_map.get(m_name, 0),
                "agents": items,
            }
        return {"maps": result_maps}

    def get_agent_compositions(
        self,
        filters: MetaFilter | None = None,
        map_name: str | None = None,
        limit: int = 20,
    ) -> dict[str, Any]:
        """Compute 5-agent team-per-game composition frequencies."""
        f = filters or MetaFilter()
        stmt = _apply_series_filters(
            select(
                Game.id.label("game_id"),
                Game.map_name,
                PlayerGameAppearance.team_id,
                PlayerGameAppearance.agent_name,
            )
            .join(Game, PlayerGameAppearance.game_id == Game.id)
            .join(Series, Game.series_id == Series.id),
            f,
        )
        if map_name:
            stmt = stmt.where(Game.map_name == map_name)

        grouped: dict[tuple[int, int, str | None], list[str | None]] = defaultdict(list)
        for row in self.db.execute(stmt).all():
            grouped[(row.game_id, row.team_id, row.map_name)].append(row.agent_name)

        comp_counts: Counter[tuple[str | None, tuple[str, ...]]] = Counter()
        excluded_incomplete = 0
        total_complete = 0

        for (_gid, _tid, m_name), agents in grouped.items():
            if len(agents) != 5 or any(a is None for a in agents):
                excluded_incomplete += 1
                continue
            total_complete += 1
            comp_key = tuple(sorted(a for a in agents if a is not None))
            comp_counts[(m_name, comp_key)] += 1

        compositions = [
            {
                "map_name": m_name,
                "agents": list(comp_key),
                "count": cnt,
                "pct_of_complete_team_games": (
                    round((cnt / total_complete) * 100, 2)
                    if total_complete > 0
                    else 0.0
                ),
            }
            for (m_name, comp_key), cnt in comp_counts.most_common(limit)
        ]

        return {
            "total_complete_team_games": total_complete,
            "excluded_incomplete_team_games": excluded_incomplete,
            "compositions": compositions,
        }

    def get_team_agent_preferences(
        self,
        filters: MetaFilter | None = None,
        team_id: int | None = None,
    ) -> dict[str, Any]:
        """Compute per-team agent appearance share and team-specific pick rate."""
        f = filters or MetaFilter()

        tg_stmt = _apply_series_filters(
            select(
                Team.id.label("team_id"),
                Team.name.label("team_name"),
                func.count(GameTeamResult.id).label("team_games_played"),
            )
            .join(GameTeamResult, GameTeamResult.team_id == Team.id)
            .join(Game, GameTeamResult.game_id == Game.id)
            .join(Series, Game.series_id == Series.id)
            .group_by(Team.id, Team.name),
            f,
        )
        if team_id is not None:
            tg_stmt = tg_stmt.where(Team.id == team_id)
        team_games_map = {
            r.team_id: {"team_name": r.team_name, "team_games_played": r.team_games_played}
            for r in self.db.execute(tg_stmt).all()
        }

        app_stmt = _apply_series_filters(
            select(
                PlayerGameAppearance.team_id,
                PlayerGameAppearance.agent_name,
                func.count(PlayerGameAppearance.id).label("appearances"),
                func.count(func.distinct(PlayerGameAppearance.game_id)).label(
                    "team_games_picked"
                ),
            )
            .join(Game, PlayerGameAppearance.game_id == Game.id)
            .join(Series, Game.series_id == Series.id)
            .where(PlayerGameAppearance.agent_name.is_not(None))
            .group_by(PlayerGameAppearance.team_id, PlayerGameAppearance.agent_name),
            f,
        )
        if team_id is not None:
            app_stmt = app_stmt.where(PlayerGameAppearance.team_id == team_id)

        team_apps: dict[int, list[dict[str, Any]]] = defaultdict(list)
        team_total_apps: Counter[int] = Counter()
        for tid, a_name, apps, tg_picked in self.db.execute(app_stmt).all():
            team_total_apps[tid] += apps
            team_apps[tid].append(
                {
                    "agent_name": a_name,
                    "appearances": apps,
                    "team_games_picked": tg_picked,
                }
            )

        teams_out = []
        for tid, info in sorted(
            team_games_map.items(), key=lambda x: (-x[1]["team_games_played"], x[1]["team_name"])
        ):
            total_apps = team_total_apps[tid]
            tg_played = info["team_games_played"]
            prefs = []
            for item in sorted(
                team_apps.get(tid, []), key=lambda x: (-x["appearances"], x["agent_name"])
            ):
                prefs.append(
                    {
                        **item,
                        "appearance_share_pct": (
                            round((item["appearances"] / total_apps) * 100, 2)
                            if total_apps > 0
                            else 0.0
                        ),
                        "pick_rate_pct": (
                            round((item["team_games_picked"] / tg_played) * 100, 2)
                            if tg_played > 0
                            else 0.0
                        ),
                    }
                )
            teams_out.append(
                {
                    "team_id": tid,
                    "team_name": info["team_name"],
                    "team_games_played": tg_played,
                    "non_null_appearances": total_apps,
                    "agents": prefs,
                }
            )

        return {"teams": teams_out}
