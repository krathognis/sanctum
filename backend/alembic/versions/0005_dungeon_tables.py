"""Add dungeon, dungeon_rooms, room_contents tables (Phase 9)

Revision ID: 0005
Revises: 0004
Create Date: 2026-05-18
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "dungeons",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("campaign_id", UUID(as_uuid=True), sa.ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False),
        sa.Column("hex_cell_id", UUID(as_uuid=True), sa.ForeignKey("hex_cells.id"), nullable=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("dungeon_type", sa.String(50), server_default="cave"),
        sa.Column("level_range_min", sa.Integer, server_default="1"),
        sa.Column("level_range_max", sa.Integer, server_default="3"),
        sa.Column("faction_id", UUID(as_uuid=True), sa.ForeignKey("factions.id"), nullable=True),
        sa.Column("tags", JSONB, server_default=sa.text("'[]'::jsonb")),
        sa.Column("notes", sa.Text, server_default=""),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "dungeon_rooms",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("dungeon_id", UUID(as_uuid=True), sa.ForeignKey("dungeons.id", ondelete="CASCADE"), nullable=False),
        sa.Column("room_number", sa.Integer, nullable=False),
        sa.Column("description", sa.Text, server_default=""),
        sa.Column("connections", JSONB, server_default=sa.text("'[]'::jsonb")),
        sa.Column("width_ft", sa.Integer, server_default="20"),
        sa.Column("length_ft", sa.Integer, server_default="20"),
        sa.Column("light", sa.String(20), server_default="none"),
        sa.Column("terrain", sa.String(50), server_default="stone"),
        sa.Column("explored", sa.Boolean, server_default="false"),
        sa.Column("contents_revealed", sa.Boolean, server_default="false"),
        sa.Column("notes", sa.Text, server_default=""),
    )

    op.create_table(
        "room_contents",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("room_id", UUID(as_uuid=True), sa.ForeignKey("dungeon_rooms.id", ondelete="CASCADE"), nullable=False),
        sa.Column("content_type", sa.String(20), nullable=False),
        sa.Column("content_data", JSONB, server_default=sa.text("'{}'::jsonb")),
        sa.Column("revealed", sa.Boolean, server_default="false"),
    )


def downgrade():
    op.drop_table("room_contents")
    op.drop_table("dungeon_rooms")
    op.drop_table("dungeons")
