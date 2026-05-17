"""Add oracle_states table for Mythic GME

Revision ID: 0004
Revises: 0003
Create Date: 2026-05-17
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "oracle_states",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("campaign_id", UUID(as_uuid=True), sa.ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("chaos_factor", sa.Integer, server_default="5"),
        sa.Column("scene_number", sa.Integer, server_default="1"),
        sa.Column("log", JSONB, server_default=sa.text("'[]'::jsonb")),
    )


def downgrade():
    op.drop_table("oracle_states")
