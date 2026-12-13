"""SQLAlchemy 2.0 ORM models for STRATOS PostgreSQL schema."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""


class TimestampMixin:
    """Standard created_at and updated_at audit timestamps."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class Competition(TimestampMixin, Base):
    __tablename__ = "competitions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    grid_tournament_id: Mapped[str] = mapped_column(
        String(64), unique=True, index=True, nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str | None] = mapped_column(String(64), nullable=True)

    series: Mapped[list[Series]] = relationship(back_populates="competition")


class Team(TimestampMixin, Base):
    __tablename__ = "teams"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    grid_team_id: Mapped[str] = mapped_column(
        String(64), unique=True, index=True, nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)


class Player(TimestampMixin, Base):
    __tablename__ = "players"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    grid_player_id: Mapped[str] = mapped_column(
        String(64), unique=True, index=True, nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)


class Series(TimestampMixin, Base):
    __tablename__ = "series"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    grid_series_id: Mapped[str] = mapped_column(
        String(64), unique=True, index=True, nullable=False
    )
    competition_id: Mapped[int] = mapped_column(
        ForeignKey("competitions.id"), index=True, nullable=False
    )
    title_id: Mapped[str] = mapped_column(String(32), default="6", nullable=False)
    start_time_scheduled: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), index=True, nullable=True
    )
    started: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    finished: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    valid: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    ingestion_status: Mapped[str] = mapped_column(
        String(32), default="pending", index=True, nullable=False
    )
    retrieved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    competition: Mapped[Competition] = relationship(back_populates="series")
    series_teams: Mapped[list[SeriesTeam]] = relationship(
        back_populates="series", cascade="all, delete-orphan"
    )
    games: Mapped[list[Game]] = relationship(
        back_populates="series", cascade="all, delete-orphan"
    )


class SeriesTeam(Base):
    __tablename__ = "series_teams"
    __table_args__ = (
        UniqueConstraint("series_id", "team_id", name="uq_series_teams_series_team"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    series_id: Mapped[int] = mapped_column(
        ForeignKey("series.id", ondelete="CASCADE"), index=True, nullable=False
    )
    team_id: Mapped[int] = mapped_column(
        ForeignKey("teams.id"), index=True, nullable=False
    )
    won: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    map_wins: Mapped[int | None] = mapped_column(Integer, nullable=True)
    kills: Mapped[int | None] = mapped_column(Integer, nullable=True)
    deaths: Mapped[int | None] = mapped_column(Integer, nullable=True)

    series: Mapped[Series] = relationship(back_populates="series_teams")
    team: Mapped[Team] = relationship()


class Game(TimestampMixin, Base):
    __tablename__ = "games"
    __table_args__ = (
        UniqueConstraint("series_id", "sequence_number", name="uq_games_series_seq"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    grid_game_id: Mapped[str] = mapped_column(
        String(64), unique=True, index=True, nullable=False
    )
    series_id: Mapped[int] = mapped_column(
        ForeignKey("series.id", ondelete="CASCADE"), index=True, nullable=False
    )
    sequence_number: Mapped[int] = mapped_column(Integer, nullable=False)
    map_name: Mapped[str | None] = mapped_column(String(64), nullable=True)
    finished: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    series: Mapped[Series] = relationship(back_populates="games")
    team_results: Mapped[list[GameTeamResult]] = relationship(
        back_populates="game", cascade="all, delete-orphan"
    )
    player_appearances: Mapped[list[PlayerGameAppearance]] = relationship(
        back_populates="game", cascade="all, delete-orphan"
    )


class GameTeamResult(Base):
    __tablename__ = "game_team_results"
    __table_args__ = (
        UniqueConstraint("game_id", "team_id", name="uq_game_team_results_game_team"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    game_id: Mapped[int] = mapped_column(
        ForeignKey("games.id", ondelete="CASCADE"), index=True, nullable=False
    )
    team_id: Mapped[int] = mapped_column(
        ForeignKey("teams.id"), index=True, nullable=False
    )
    won: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    round_score: Mapped[int | None] = mapped_column(Integer, nullable=True)

    game: Mapped[Game] = relationship(back_populates="team_results")
    team: Mapped[Team] = relationship()


class PlayerGameAppearance(Base):
    __tablename__ = "player_game_appearances"
    __table_args__ = (
        UniqueConstraint(
            "game_id", "player_id", name="uq_player_game_appearances_game_player"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    game_id: Mapped[int] = mapped_column(
        ForeignKey("games.id", ondelete="CASCADE"), index=True, nullable=False
    )
    team_id: Mapped[int] = mapped_column(
        ForeignKey("teams.id"), index=True, nullable=False
    )
    player_id: Mapped[int] = mapped_column(
        ForeignKey("players.id"), index=True, nullable=False
    )
    grid_character_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    agent_name: Mapped[str | None] = mapped_column(String(64), nullable=True)

    game: Mapped[Game] = relationship(back_populates="player_appearances")
    team: Mapped[Team] = relationship()
    player: Mapped[Player] = relationship()
