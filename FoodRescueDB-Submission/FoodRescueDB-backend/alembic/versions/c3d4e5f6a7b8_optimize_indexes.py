"""optimize indexes for concurrency and query performance

Revision ID: c3d4e5f6a7b8
Revises: 5f8a2c1b9e4d
Create Date: 2026-11-07
"""

import sqlalchemy as sa
from alembic import op

revision = "c3d4e5f6a7b8"
down_revision = "5f8a2c1b9e4d"
branch_labels = None
depends_on = None


def upgrade():
    # 1. Replace the "active" partial unique index: a student may reserve each
    #    batch at most once ever (reserved OR collected).
    op.drop_index("uq_reservations_active_student_batch", table_name="reservations")
    op.create_index(
        "uq_active_reservation",
        "reservations",
        ["student_id", "food_batch_id"],
        unique=True,
        postgresql_where=sa.text("status IN ('reserved', 'collected')"),
    )

    # 2. Query-oriented indexes.
    op.create_index(
        "ix_batches_available_deadline",
        "food_batches",
        ["pickup_end"],
        postgresql_where=sa.text("status = 'available'"),
    )
    op.create_index(
        "ix_batches_provider_created",
        "food_batches",
        ["provider_id", sa.text("created_at DESC")],
    )
    op.create_index(
        "ix_reservations_student_reserved",
        "reservations",
        ["student_id", sa.text("created_at DESC")],
    )
    op.create_index(
        "ix_reservations_status_reserved",
        "reservations",
        ["status", sa.text("created_at DESC")],
    )


def downgrade():
    op.drop_index("ix_reservations_status_reserved", table_name="reservations")
    op.drop_index("ix_reservations_student_reserved", table_name="reservations")
    op.drop_index("ix_batches_provider_created", table_name="food_batches")
    op.drop_index("ix_batches_available_deadline", table_name="food_batches")
    op.drop_index("uq_active_reservation", table_name="reservations")
    op.create_index(
        "uq_reservations_active_student_batch",
        "reservations",
        ["student_id", "food_batch_id"],
        unique=True,
        postgresql_where=sa.text("status = 'reserved'"),
    )
