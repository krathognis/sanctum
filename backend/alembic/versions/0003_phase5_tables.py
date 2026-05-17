"""Phase 5 tables: factions, npc_relationships, calendar_states, thread_events

Revision ID: 0003
Revises: 0002
Create Date: 2026-05-17
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "factions",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("campaign_id", UUID(as_uuid=True), sa.ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("category", sa.String(50), server_default="neutral"),
        sa.Column("hp_current", sa.Integer, server_default="4"),
        sa.Column("hp_max", sa.Integer, server_default="4"),
        sa.Column("income", sa.Integer, server_default="1"),
        sa.Column("experience", sa.Integer, server_default="0"),
        sa.Column("tier", sa.Integer, server_default="1"),
        sa.Column("goal", sa.Text, server_default=""),
        sa.Column("vault_path", sa.String(500), nullable=True),
        sa.Column("notes", sa.Text, server_default=""),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )
    op.create_index("ix_factions_campaign", "factions", ["campaign_id"])

    op.create_table(
        "faction_assets",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("faction_id", UUID(as_uuid=True), sa.ForeignKey("factions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("asset_type", sa.String(20), server_default="wealth"),
        sa.Column("cost", sa.Integer, server_default="1"),
        sa.Column("hp_current", sa.Integer, server_default="1"),
        sa.Column("hp_max", sa.Integer, server_default="1"),
        sa.Column("attack_bonus", sa.Integer, server_default="0"),
        sa.Column("counter_bonus", sa.Integer, server_default="0"),
        sa.Column("location", sa.String(200), server_default=""),
        sa.Column("notes", sa.Text, server_default=""),
    )

    op.create_table(
        "faction_turns",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("faction_id", UUID(as_uuid=True), sa.ForeignKey("factions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("session_id", UUID(as_uuid=True), nullable=True),
        sa.Column("action_type", sa.String(50), server_default=""),
        sa.Column("description", sa.Text, server_default=""),
        sa.Column("outcome", sa.Text, server_default=""),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "npc_relationships",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("campaign_id", UUID(as_uuid=True), sa.ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False),
        sa.Column("from_path", sa.String(500), nullable=False),
        sa.Column("to_path", sa.String(500), nullable=False),
        sa.Column("relationship_type", sa.String(50), server_default="neutral"),
        sa.Column("strength", sa.Integer, server_default="0"),
        sa.Column("notes", sa.Text, server_default=""),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )
    op.create_index("ix_npc_rel_campaign", "npc_relationships", ["campaign_id"])

    op.create_table(
        "calendar_states",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("campaign_id", UUID(as_uuid=True), sa.ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("year", sa.Integer, server_default="1"),
        sa.Column("month", sa.Integer, server_default="1"),
        sa.Column("day", sa.Integer, server_default="1"),
        sa.Column("hour", sa.Integer, server_default="8"),
        sa.Column("calendar_name", sa.String(100), server_default="Campaign Calendar"),
        sa.Column("months", JSONB, server_default=sa.text("'[]'::jsonb")),
        sa.Column("rations", JSONB, server_default=sa.text("'{}'::jsonb")),
        sa.Column("light_hours", sa.Float, server_default="6.0"),
    )

    op.create_table(
        "thread_events",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("thread_id", UUID(as_uuid=True), sa.ForeignKey("threads.id", ondelete="CASCADE"), nullable=False),
        sa.Column("session_id", UUID(as_uuid=True), nullable=True),
        sa.Column("text", sa.Text, nullable=False),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )
    op.create_index("ix_thread_events_thread", "thread_events", ["thread_id"])


def downgrade():
    op.drop_table("thread_events")
    op.drop_table("calendar_states")
    op.drop_table("npc_relationships")
    op.drop_table("faction_turns")
    op.drop_table("faction_assets")
    op.drop_table("factions")
