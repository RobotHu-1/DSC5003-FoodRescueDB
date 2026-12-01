"""add expired reservation status

Revision ID: d4e5f6a7b8c9
Revises: c3d4e5f6a7b8
Create Date: 2026-11-10
"""

from alembic import op

revision = "d4e5f6a7b8c9"
down_revision = "c3d4e5f6a7b8"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("ALTER TYPE reservation_status ADD VALUE IF NOT EXISTS 'expired'")


def downgrade():
    # PostgreSQL cannot remove an enum value; leave it in place on downgrade.
    pass
