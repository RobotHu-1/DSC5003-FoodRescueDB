"""add food batches and reservations

Revision ID: 4f3b2c1d0e9a
Revises: 9d292a26e3b4
Create Date: 2026-11-05 12:00:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "4f3b2c1d0e9a"
down_revision: Union[str, Sequence[str], None] = "9d292a26e3b4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


food_batch_status = sa.Enum(
    "available", "exhausted", "closed", name="food_batch_status"
)
reservation_status = sa.Enum(
    "reserved", "cancelled", "collected", name="reservation_status"
)


def upgrade() -> None:
    op.create_table(
        "food_batches",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("provider_id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=120), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("quantity_total", sa.Integer(), nullable=False),
        sa.Column("quantity_available", sa.Integer(), nullable=False),
        sa.Column("unit", sa.String(length=30), nullable=False),
        sa.Column("pickup_location", sa.String(length=255), nullable=False),
        sa.Column("pickup_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("pickup_end", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", food_batch_status, nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "quantity_available >= 0 AND quantity_available <= quantity_total",
            name="ck_food_batches_available_range",
        ),
        sa.CheckConstraint(
            "quantity_total > 0", name="ck_food_batches_total_positive"
        ),
        sa.ForeignKeyConstraint(
            ["provider_id"], ["users.id"], ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_food_batches_provider_id", "food_batches", ["provider_id"]
    )
    op.create_index(
        "ix_food_batches_status_pickup_end",
        "food_batches",
        ["status", "pickup_end"],
    )

    op.create_table(
        "reservations",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("food_batch_id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("status", reservation_status, nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("cancelled_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("collected_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "quantity > 0", name="ck_reservations_quantity_positive"
        ),
        sa.ForeignKeyConstraint(
            ["food_batch_id"], ["food_batches.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["student_id"], ["users.id"], ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_reservations_food_batch_id", "reservations", ["food_batch_id"]
    )
    op.create_index(
        "ix_reservations_student_id", "reservations", ["student_id"]
    )
    op.create_index(
        "uq_reservations_active_student_batch",
        "reservations",
        ["student_id", "food_batch_id"],
        unique=True,
        postgresql_where=sa.text("status = 'reserved'"),
    )


def downgrade() -> None:
    op.drop_index(
        "uq_reservations_active_student_batch", table_name="reservations"
    )
    op.drop_index("ix_reservations_student_id", table_name="reservations")
    op.drop_index("ix_reservations_food_batch_id", table_name="reservations")
    op.drop_table("reservations")
    op.drop_index("ix_food_batches_status_pickup_end", table_name="food_batches")
    op.drop_index("ix_food_batches_provider_id", table_name="food_batches")
    op.drop_table("food_batches")
    reservation_status.drop(op.get_bind(), checkfirst=True)
    food_batch_status.drop(op.get_bind(), checkfirst=True)
