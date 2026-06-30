"""Seed sales indicators

Revision ID: b2e7c9d4a6f3
Revises: a8c4f1d2e9b7
Create Date: 2026-06-29 11:05:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision: str = "b2e7c9d4a6f3"
down_revision: Union[str, None] = "a8c4f1d2e9b7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


INDICATOR_NAMES = (
    "revenue_growth",
    "forward_price_sales",
    "forward_ps_to_revenue_growth",
)


def upgrade() -> None:
    indicator_table = sa.table(
        "indicator",
        sa.column("name", sa.String(length=100)),
    )
    op.bulk_insert(
        indicator_table,
        [{"name": indicator_name} for indicator_name in INDICATOR_NAMES],
    )


def downgrade() -> None:
    op.execute(
        sa.text(
            "DELETE FROM indicator "
            "WHERE name IN ("
            "'revenue_growth', "
            "'forward_price_sales', "
            "'forward_ps_to_revenue_growth'"
            ")"
        )
    )
