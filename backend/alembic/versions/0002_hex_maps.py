"""Add hex_maps and hex_cells tables

Revision ID: 0002
Revises: 0001
Create Date: 2026-05-17
"""
from typing import Sequence, Union
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID
from alembic import op

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "hex_maps",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("campaign_id", UUID(as_uuid=True), sa.ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False),
        sa.Column("scene_name", sa.String(200), nullable=False),
        sa.Column("hex_type", sa.Integer, nullable=False, server_default="2"),
        sa.Column("hex_size", sa.Integer, nullable=False, server_default="100"),
        sa.Column("cols", sa.Integer, nullable=False, server_default="20"),
        sa.Column("rows", sa.Integer, nullable=False, server_default="15"),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )

    op.create_table(
        "hex_cells",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("hex_map_id", UUID(as_uuid=True), sa.ForeignKey("hex_maps.id", ondelete="CASCADE"), nullable=False),
        sa.Column("col", sa.Integer, nullable=False),
        sa.Column("row", sa.Integer, nullable=False),
        sa.Column("terrain", sa.String(50), nullable=False, server_default="unknown"),
        sa.Column("explored", sa.Boolean, nullable=False, server_default="false"),
        sa.Column("has_feature", sa.Boolean, nullable=False, server_default="false"),
        sa.Column("feature_type", sa.String(50), nullable=True),
        sa.Column("vault_path", sa.String(500), nullable=True),
        sa.Column("notes", sa.Text, nullable=False, server_default=""),
        sa.UniqueConstraint("hex_map_id", "col", "row", name="uq_hex_cell_pos"),
    )

    op.create_index("ix_hex_maps_campaign_id", "hex_maps", ["campaign_id"])
    op.create_index("ix_hex_cells_hex_map_id", "hex_cells", ["hex_map_id"])
    op.create_index("ix_hex_cells_explored", "hex_cells", ["explored"])


def downgrade() -> None:
    op.drop_table("hex_cells")
    op.drop_table("hex_maps")
