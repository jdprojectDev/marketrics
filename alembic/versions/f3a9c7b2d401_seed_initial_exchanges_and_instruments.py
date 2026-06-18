"""seed initial exchanges and instruments

Revision ID: f3a9c7b2d401
Revises: de735e721f16
Create Date: 2026-06-17 12:20:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "f3a9c7b2d401"
down_revision: Union[str, None] = "de735e721f16"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    exchange_table = sa.table(
        "exchange",
        sa.column("id", sa.Integer),
        sa.column("name", sa.String),
    )
    instrument_table = sa.table(
        "instrument",
        sa.column("id", sa.Integer),
        sa.column("ticker", sa.String),
        sa.column("name", sa.String),
        sa.column("exchange_id", sa.Integer),
    )

    op.bulk_insert(
        exchange_table,
        [
            {"id": 1, "name": "NASDAQ"},
            {"id": 2, "name": "NYSE"},
            {"id": 3, "name": "GPW"},
        ],
    )

    op.bulk_insert(
        instrument_table,
        [
            {"id": 1, "ticker": "AAPL", "name": "Apple Inc.", "exchange_id": 1},
            {"id": 2, "ticker": "NVDA", "name": "NVIDIA Corporation", "exchange_id": 1},
            {"id": 3, "ticker": "CDR", "name": "CD Projekt S.A.", "exchange_id": 3},
        ],
    )


def downgrade() -> None:
    op.execute("DELETE FROM instrument WHERE ticker IN ('AAPL', 'NVDA', 'CDR')")
    op.execute("DELETE FROM exchange WHERE name IN ('NASDAQ', 'NYSE', 'GPW')")
