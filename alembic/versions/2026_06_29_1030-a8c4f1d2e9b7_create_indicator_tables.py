"""Create indicator tables

Revision ID: a8c4f1d2e9b7
Revises: 7f5a29b4c2d1
Create Date: 2026-06-29 10:30:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision: str = "a8c4f1d2e9b7"
down_revision: Union[str, None] = "7f5a29b4c2d1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


INDICATOR_NAMES = (
    "forward_earnings_yield",
    "price_to_book",
    "ev_to_operating_cash_flow",
)


def upgrade() -> None:
    op.create_table(
        "indicator",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_indicator_name", "indicator", ["name"], unique=True)

    indicator_table = sa.table(
        "indicator",
        sa.column("name", sa.String(length=100)),
    )
    op.bulk_insert(
        indicator_table,
        [{"name": indicator_name} for indicator_name in INDICATOR_NAMES],
    )

    op.create_table(
        "indicator_result",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("indicator_id", sa.Integer(), nullable=False),
        sa.Column("instrument_id", sa.Integer(), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("value", sa.Numeric(precision=24, scale=8), nullable=True),
        sa.Column(
            "status",
            sa.Enum(
                "success",
                "empty",
                "failed",
                name="indicatorresultstatus",
                native_enum=False,
                length=20,
            ),
            nullable=False,
        ),
        sa.Column("reason", sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(["indicator_id"], ["indicator.id"]),
        sa.ForeignKeyConstraint(["instrument_id"], ["instrument.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "idx_indicator_result_indicator_instrument_date",
        "indicator_result",
        ["indicator_id", "instrument_id", "date"],
        unique=True,
    )
    op.create_index(
        "idx_indicator_result_instrument_date",
        "indicator_result",
        ["instrument_id", "date"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "idx_indicator_result_instrument_date",
        table_name="indicator_result",
    )
    op.drop_index(
        "idx_indicator_result_indicator_instrument_date",
        table_name="indicator_result",
    )
    op.drop_table("indicator_result")
    op.drop_index("idx_indicator_name", table_name="indicator")
    op.drop_table("indicator")
