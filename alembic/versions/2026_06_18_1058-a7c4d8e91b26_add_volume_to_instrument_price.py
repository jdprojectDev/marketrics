"""Add volume to instrument price

Revision ID: a7c4d8e91b26
Revises: e1b36a43472d
Create Date: 2026-06-18 10:58:06

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "a7c4d8e91b26"
down_revision: Union[str, None] = "e1b36a43472d"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "instrument_price",
        sa.Column(
            "volume",
            sa.BigInteger(),
            server_default=sa.text("0"),
            nullable=False,
        ),
    )
    op.alter_column(
        "instrument_price",
        "volume",
        existing_type=sa.BigInteger(),
        existing_nullable=False,
        server_default=None,
    )


def downgrade() -> None:
    op.drop_column("instrument_price", "volume")
