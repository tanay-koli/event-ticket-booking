"""event tiers and image_url

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-13 00:00:00
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "events",
        sa.Column("image_url", sa.String(length=512), nullable=True),
    )

    op.create_table(
        "event_tiers",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("event_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.Column(
            "description", sa.String(length=255), nullable=False, server_default=""
        ),
        sa.Column("zone", sa.String(length=40), nullable=False, server_default="ga"),
        sa.Column("price", sa.Integer(), nullable=False),
        sa.Column("total_seats", sa.Integer(), nullable=False),
        sa.Column("seats_available", sa.Integer(), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.ForeignKeyConstraint(["event_id"], ["events.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("event_id", "name", name="uq_event_tiers_event_name"),
        sa.CheckConstraint(
            "zone IN ('ga', 'vip', 'fanpit', 'lounge', 'seated')",
            name="ck_event_tiers_zone",
        ),
        sa.CheckConstraint("price >= 0", name="ck_event_tiers_price_non_negative"),
        sa.CheckConstraint(
            "total_seats >= 0", name="ck_event_tiers_total_non_negative"
        ),
        sa.CheckConstraint(
            "seats_available >= 0", name="ck_event_tiers_seats_non_negative"
        ),
        sa.CheckConstraint(
            "seats_available <= total_seats",
            name="ck_event_tiers_seats_within_total",
        ),
    )
    op.create_index("ix_event_tiers_event_id", "event_tiers", ["event_id"])

    with op.batch_alter_table("bookings") as batch_op:
        batch_op.add_column(sa.Column("tier_id", sa.Integer(), nullable=True))
        batch_op.add_column(
            sa.Column("tier_name", sa.String(length=80), nullable=True)
        )
        batch_op.create_index("ix_bookings_tier_id", ["tier_id"])
        batch_op.create_foreign_key(
            "fk_bookings_tier_id",
            "event_tiers",
            ["tier_id"],
            ["id"],
            ondelete="SET NULL",
        )


def downgrade() -> None:
    with op.batch_alter_table("bookings") as batch_op:
        batch_op.drop_constraint("fk_bookings_tier_id", type_="foreignkey")
        batch_op.drop_index("ix_bookings_tier_id")
        batch_op.drop_column("tier_name")
        batch_op.drop_column("tier_id")

    op.drop_index("ix_event_tiers_event_id", table_name="event_tiers")
    op.drop_table("event_tiers")
    op.drop_column("events", "image_url")
