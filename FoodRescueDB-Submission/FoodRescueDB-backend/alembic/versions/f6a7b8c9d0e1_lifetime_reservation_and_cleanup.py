"""lifetime reservation uniqueness + drop redundant indexes

Revision ID: f6a7b8c9d0e1
Revises: e5f6a7b8c9d0
Create Date: 2026-11-10
"""

import sqlalchemy as sa
from alembic import op

revision = "f6a7b8c9d0e1"
down_revision = "e5f6a7b8c9d0"
branch_labels = None
depends_on = None


def upgrade():
    # A student may reserve each batch at most once ever (including expired),
    # so the partial unique index becomes a full unique constraint.
    op.drop_index("uq_active_reservation", table_name="reservations")
    op.create_index(
        "uq_active_reservation",
        "reservations",
        ["student_id", "food_batch_id"],
        unique=True,
    )
    # Drop redundant single-column indexes covered by composite ones.
    op.drop_index("ix_food_batches_provider_id", table_name="food_batches")
    op.drop_index("ix_reservations_student_id", table_name="reservations")


def downgrade():
    op.create_index("ix_reservations_student_id", "reservations", ["student_id"])
    op.create_index("ix_food_batches_provider_id", "food_batches", ["provider_id"])
    op.drop_index("uq_active_reservation", table_name="reservations")
    op.create_index(
        "uq_active_reservation",
        "reservations",
        ["student_id", "food_batch_id"],
        unique=True,
        postgresql_where=sa.text("status IN ('reserved', 'collected')"),
    )
