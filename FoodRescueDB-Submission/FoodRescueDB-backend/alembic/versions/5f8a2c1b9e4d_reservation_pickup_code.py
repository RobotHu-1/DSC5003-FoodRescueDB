"""reservation: one portion, pickup code, drop cancel

Revision ID: 5f8a2c1b9e4d
Revises: 4f3b2c1d0e9a
Create Date: 2026-11-06
"""

import sqlalchemy as sa
from alembic import op

revision = "5f8a2c1b9e4d"
down_revision = "4f3b2c1d0e9a"
branch_labels = None
depends_on = None


def upgrade():
    # 1. Remove cancelled reservations — the new model no longer supports cancel.
    op.execute("DELETE FROM reservations WHERE status = 'cancelled'")

    # 2. Add pickup_code and backfill existing rows.
    op.add_column(
        "reservations", sa.Column("pickup_code", sa.String(16), nullable=True)
    )
    op.execute("UPDATE reservations SET pickup_code = 'LEGACY' || id::text")
    op.alter_column("reservations", "pickup_code", nullable=False)
    op.create_unique_constraint(
        "uq_reservations_pickup_code", "reservations", ["pickup_code"]
    )

    # 3. Drop quantity (and its check constraint) and cancelled_at.
    op.execute(
        "ALTER TABLE reservations DROP CONSTRAINT IF EXISTS ck_reservations_quantity_positive"
    )
    op.drop_column("reservations", "quantity")
    op.drop_column("reservations", "cancelled_at")

    # 4. Rebuild the status enum without 'cancelled'.
    op.drop_index("uq_reservations_active_student_batch", table_name="reservations")
    op.execute("ALTER TYPE reservation_status RENAME TO reservation_status_old")
    op.execute("CREATE TYPE reservation_status AS ENUM ('reserved', 'collected')")
    op.execute(
        "ALTER TABLE reservations ALTER COLUMN status TYPE reservation_status "
        "USING status::text::reservation_status"
    )
    op.execute("DROP TYPE reservation_status_old")
    op.create_index(
        "uq_reservations_active_student_batch",
        "reservations",
        ["student_id", "food_batch_id"],
        unique=True,
        postgresql_where=sa.text("status = 'reserved'"),
    )


def downgrade():
    # Re-add cancelled_at / quantity, and restore the three-value enum.
    op.add_column(
        "reservations", sa.Column("cancelled_at", sa.DateTime(timezone=True), nullable=True)
    )
    op.add_column("reservations", sa.Column("quantity", sa.Integer(), nullable=True))
    op.execute("UPDATE reservations SET quantity = 1")

    op.execute("ALTER TYPE reservation_status RENAME TO reservation_status_old")
    op.execute(
        "CREATE TYPE reservation_status AS ENUM ('reserved', 'cancelled', 'collected')"
    )
    op.execute(
        "ALTER TABLE reservations ALTER COLUMN status TYPE reservation_status "
        "USING status::text::reservation_status"
    )
    op.execute("DROP TYPE reservation_status_old")

    op.drop_constraint("uq_reservations_pickup_code", "reservations", type_="unique")
    op.drop_column("reservations", "pickup_code")
