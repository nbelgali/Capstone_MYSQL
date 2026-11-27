"""Add optional device location.

Revision ID: 0002_device_location
Revises: 0001_netpulse_tables
"""
from alembic import op
import sqlalchemy as sa

revision = "0002_device_location"
down_revision = "0001_netpulse_tables"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("devices", sa.Column("location", sa.String(length=200), nullable=True))


def downgrade() -> None:
    op.drop_column("devices", "location")