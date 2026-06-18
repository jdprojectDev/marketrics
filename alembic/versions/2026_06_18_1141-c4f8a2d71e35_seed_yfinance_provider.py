"""Seed yfinance provider

Revision ID: c4f8a2d71e35
Revises: b9e2f6a13c47
Create Date: 2026-06-18 11:41:34

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "c4f8a2d71e35"
down_revision: Union[str, None] = "b9e2f6a13c47"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    data_provider = sa.table(
        "data_provider",
        sa.column("name", sa.String(length=100)),
    )
    op.bulk_insert(data_provider, [{"name": "yfinance"}])


def downgrade() -> None:
    op.execute(
        sa.text("DELETE FROM data_provider WHERE name = :name").bindparams(
            name="yfinance"
        )
    )
