"""Initial schema

Revision ID: 0001
Revises:
Create Date: 2026-05-17
"""
from typing import Sequence, Union
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB
from alembic import op

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "campaigns",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("system", sa.String(20), nullable=False, server_default="ose"),
        sa.Column("description", sa.Text, nullable=False, server_default=""),
        sa.Column("vault_subfolder", sa.String(200), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )

    op.create_table(
        "characters",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("campaign_id", UUID(as_uuid=True), sa.ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("player", sa.String(100), nullable=False, server_default="solo"),
        sa.Column("character_class", sa.String(100), nullable=False, server_default=""),
        sa.Column("race", sa.String(100), nullable=False, server_default=""),
        sa.Column("level", sa.Integer, nullable=False, server_default="1"),
        sa.Column("xp", sa.Integer, nullable=False, server_default="0"),
        sa.Column("xp_next", sa.Integer, nullable=False, server_default="0"),
        sa.Column("hp_current", sa.Integer, nullable=False, server_default="0"),
        sa.Column("hp_max", sa.Integer, nullable=False, server_default="0"),
        sa.Column("ac", sa.Integer, nullable=False, server_default="9"),
        sa.Column("strength", sa.Integer, nullable=False, server_default="10"),
        sa.Column("intelligence", sa.Integer, nullable=False, server_default="10"),
        sa.Column("wisdom", sa.Integer, nullable=False, server_default="10"),
        sa.Column("dexterity", sa.Integer, nullable=False, server_default="10"),
        sa.Column("constitution", sa.Integer, nullable=False, server_default="10"),
        sa.Column("charisma", sa.Integer, nullable=False, server_default="10"),
        sa.Column("save_death", sa.Integer, nullable=False, server_default="0"),
        sa.Column("save_wands", sa.Integer, nullable=False, server_default="0"),
        sa.Column("save_paralysis", sa.Integer, nullable=False, server_default="0"),
        sa.Column("save_breath", sa.Integer, nullable=False, server_default="0"),
        sa.Column("save_spells", sa.Integer, nullable=False, server_default="0"),
        sa.Column("gold", sa.Float, nullable=False, server_default="0"),
        sa.Column("inventory", JSONB, nullable=False, server_default="[]"),
        sa.Column("spells", JSONB, nullable=False, server_default="{}"),
        sa.Column("special_abilities", JSONB, nullable=False, server_default="[]"),
        sa.Column("is_retainer", sa.Boolean, nullable=False, server_default="false"),
        sa.Column("retainer_of_id", UUID(as_uuid=True), sa.ForeignKey("characters.id"), nullable=True),
        sa.Column("morale", sa.Integer, nullable=False, server_default="7"),
        sa.Column("wage", sa.Float, nullable=False, server_default="0"),
        sa.Column("status", sa.String(20), nullable=False, server_default="active"),
        sa.Column("notes", sa.Text, nullable=False, server_default=""),
        sa.Column("extra", JSONB, nullable=False, server_default="{}"),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )

    op.create_table(
        "sessions",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("campaign_id", UUID(as_uuid=True), sa.ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False),
        sa.Column("session_number", sa.Integer, nullable=False, server_default="1"),
        sa.Column("started_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column("ended_at", sa.DateTime, nullable=True),
        sa.Column("location", sa.String(200), nullable=False, server_default=""),
        sa.Column("scene", sa.Text, nullable=False, server_default=""),
        sa.Column("notes", sa.Text, nullable=False, server_default=""),
        sa.Column("xp_awarded", sa.Integer, nullable=False, server_default="0"),
        sa.Column("gold_recovered", sa.Float, nullable=False, server_default="0"),
        sa.Column("party_snapshot", JSONB, nullable=False, server_default="[]"),
    )

    op.create_table(
        "journal_entries",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("session_id", UUID(as_uuid=True), sa.ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("text", sa.Text, nullable=False),
        sa.Column("tags", JSONB, nullable=False, server_default="[]"),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )

    op.create_table(
        "threads",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("campaign_id", UUID(as_uuid=True), sa.ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="open"),
        sa.Column("opened_in_session_id", UUID(as_uuid=True), sa.ForeignKey("sessions.id"), nullable=True),
        sa.Column("closed_in_session_id", UUID(as_uuid=True), sa.ForeignKey("sessions.id"), nullable=True),
        sa.Column("notes", sa.Text, nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )

    op.create_index("ix_characters_campaign_id", "characters", ["campaign_id"])
    op.create_index("ix_sessions_campaign_id", "sessions", ["campaign_id"])
    op.create_index("ix_threads_campaign_id", "threads", ["campaign_id"])
    op.create_index("ix_threads_status", "threads", ["status"])
    op.create_index("ix_journal_entries_session_id", "journal_entries", ["session_id"])


def downgrade() -> None:
    op.drop_table("journal_entries")
    op.drop_table("threads")
    op.drop_table("sessions")
    op.drop_table("characters")
    op.drop_table("campaigns")
