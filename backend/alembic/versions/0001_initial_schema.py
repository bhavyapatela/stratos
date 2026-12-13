"""initial schema

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-13 16:55:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0001_initial_schema"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "competitions",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("grid_tournament_id", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("category", sa.String(length=64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_competitions_grid_tournament_id"), "competitions", ["grid_tournament_id"], unique=True)

    op.create_table(
        "teams",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("grid_team_id", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_teams_grid_team_id"), "teams", ["grid_team_id"], unique=True)

    op.create_table(
        "players",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("grid_player_id", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_players_grid_player_id"), "players", ["grid_player_id"], unique=True)

    op.create_table(
        "series",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("grid_series_id", sa.String(length=64), nullable=False),
        sa.Column("competition_id", sa.Integer(), nullable=False),
        sa.Column("title_id", sa.String(length=32), nullable=False),
        sa.Column("start_time_scheduled", sa.DateTime(timezone=True), nullable=True),
        sa.Column("started", sa.Boolean(), nullable=True),
        sa.Column("finished", sa.Boolean(), nullable=True),
        sa.Column("valid", sa.Boolean(), nullable=True),
        sa.Column("ingestion_status", sa.String(length=32), nullable=False),
        sa.Column("retrieved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["competition_id"], ["competitions.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_series_competition_id"), "series", ["competition_id"], unique=False)
    op.create_index(op.f("ix_series_grid_series_id"), "series", ["grid_series_id"], unique=True)
    op.create_index(op.f("ix_series_ingestion_status"), "series", ["ingestion_status"], unique=False)
    op.create_index(op.f("ix_series_start_time_scheduled"), "series", ["start_time_scheduled"], unique=False)

    op.create_table(
        "series_teams",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("series_id", sa.Integer(), nullable=False),
        sa.Column("team_id", sa.Integer(), nullable=False),
        sa.Column("won", sa.Boolean(), nullable=True),
        sa.Column("map_wins", sa.Integer(), nullable=True),
        sa.Column("kills", sa.Integer(), nullable=True),
        sa.Column("deaths", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["series_id"], ["series.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["team_id"], ["teams.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("series_id", "team_id", name="uq_series_teams_series_team"),
    )
    op.create_index(op.f("ix_series_teams_series_id"), "series_teams", ["series_id"], unique=False)
    op.create_index(op.f("ix_series_teams_team_id"), "series_teams", ["team_id"], unique=False)

    op.create_table(
        "games",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("grid_game_id", sa.String(length=64), nullable=False),
        sa.Column("series_id", sa.Integer(), nullable=False),
        sa.Column("sequence_number", sa.Integer(), nullable=False),
        sa.Column("map_name", sa.String(length=64), nullable=True),
        sa.Column("finished", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["series_id"], ["series.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("series_id", "sequence_number", name="uq_games_series_seq"),
    )
    op.create_index(op.f("ix_games_grid_game_id"), "games", ["grid_game_id"], unique=True)
    op.create_index(op.f("ix_games_series_id"), "games", ["series_id"], unique=False)

    op.create_table(
        "game_team_results",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("game_id", sa.Integer(), nullable=False),
        sa.Column("team_id", sa.Integer(), nullable=False),
        sa.Column("won", sa.Boolean(), nullable=True),
        sa.Column("round_score", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["game_id"], ["games.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["team_id"], ["teams.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("game_id", "team_id", name="uq_game_team_results_game_team"),
    )
    op.create_index(op.f("ix_game_team_results_game_id"), "game_team_results", ["game_id"], unique=False)
    op.create_index(op.f("ix_game_team_results_team_id"), "game_team_results", ["team_id"], unique=False)

    op.create_table(
        "player_game_appearances",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("game_id", sa.Integer(), nullable=False),
        sa.Column("team_id", sa.Integer(), nullable=False),
        sa.Column("player_id", sa.Integer(), nullable=False),
        sa.Column("grid_character_id", sa.String(length=64), nullable=True),
        sa.Column("agent_name", sa.String(length=64), nullable=True),
        sa.ForeignKeyConstraint(["game_id"], ["games.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["player_id"], ["players.id"]),
        sa.ForeignKeyConstraint(["team_id"], ["teams.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("game_id", "player_id", name="uq_player_game_appearances_game_player"),
    )
    op.create_index(op.f("ix_player_game_appearances_game_id"), "player_game_appearances", ["game_id"], unique=False)
    op.create_index(op.f("ix_player_game_appearances_player_id"), "player_game_appearances", ["player_id"], unique=False)
    op.create_index(op.f("ix_player_game_appearances_team_id"), "player_game_appearances", ["team_id"], unique=False)


def downgrade() -> None:
    op.drop_table("player_game_appearances")
    op.drop_table("game_team_results")
    op.drop_table("games")
    op.drop_table("series_teams")
    op.drop_table("series")
    op.drop_table("players")
    op.drop_table("teams")
    op.drop_table("competitions")
