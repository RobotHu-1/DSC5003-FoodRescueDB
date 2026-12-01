"""rename reservation unique index to reflect lifetime semantics

Revision ID: a1b2c3d4e5f6
Revises: f6a7b8c9d0e1
Create Date: 2026-11-10
"""

from alembic import op

revision = "a1b2c3d4e5f6"
down_revision = "f6a7b8c9d0e1"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        "ALTER INDEX uq_active_reservation RENAME TO uq_reservation_student_batch"
    )


def downgrade():
    op.execute(
        "ALTER INDEX uq_reservation_student_batch RENAME TO uq_active_reservation"
    )
