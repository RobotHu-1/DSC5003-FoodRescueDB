"""add audit columns for traceability

Revision ID: e5f6a7b8c9d0
Revises: d4e5f6a7b8c9
Create Date: 2026-11-10
"""

import sqlalchemy as sa
from alembic import op

revision = "e5f6a7b8c9d0"
down_revision = "d4e5f6a7b8c9"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "food_batches",
        sa.Column(
            "created_by_user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )
    op.add_column(
        "food_batches",
        sa.Column(
            "acting_as_user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )
    op.add_column(
        "reservations",
        sa.Column(
            "created_by_user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )
    op.add_column(
        "reservations",
        sa.Column(
            "acting_as_user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )

    # Backfill created_by from the natural owner.
    op.execute(
        "UPDATE food_batches SET created_by_user_id = provider_id "
        "WHERE created_by_user_id IS NULL"
    )
    op.execute(
        "UPDATE reservations SET created_by_user_id = student_id "
        "WHERE created_by_user_id IS NULL"
    )


def downgrade():
    op.drop_column("reservations", "acting_as_user_id")
    op.drop_column("reservations", "created_by_user_id")
    op.drop_column("food_batches", "acting_as_user_id")
    op.drop_column("food_batches", "created_by_user_id")
