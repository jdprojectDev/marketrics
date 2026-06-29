"""Create Dolt import tracking

Revision ID: eed349d3b1ef
Revises: 046449de89ad
Create Date: 2026-06-22 17:41:14.023746

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision: str = "eed349d3b1ef"
down_revision: Union[str, None] = "046449de89ad"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "dolt_import",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("repository", sa.String(length=255), nullable=False),
        sa.Column("database_name", sa.String(length=100), nullable=False),
        sa.Column("from_commit", sa.String(length=64), nullable=True),
        sa.Column("to_commit", sa.String(length=64), nullable=False),
        sa.Column(
            "mode",
            sa.Enum(
                "sync",
                "backfill",
                name="doltimportmode",
                native_enum=False,
                length=20,
            ),
            nullable=False,
        ),
        sa.Column("instrument_id", sa.Integer(), nullable=True),
        sa.Column(
            "status",
            sa.Enum(
                "running",
                "success",
                "failed",
                name="dataimportstatus",
                native_enum=False,
                length=30,
            ),
            nullable=False,
        ),
        sa.Column("started_at", sa.DateTime(), nullable=False),
        sa.Column("finished_at", sa.DateTime(), nullable=True),
        sa.Column("rows_added", sa.Integer(), nullable=False),
        sa.Column("rows_updated", sa.Integer(), nullable=False),
        sa.Column("rows_removed", sa.Integer(), nullable=False),
        sa.Column("rows_skipped", sa.Integer(), nullable=False),
        sa.Column("error_message", sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(["instrument_id"], ["instrument.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "idx_dolt_import_repository_mode_status_finished_at",
        "dolt_import",
        ["repository", "mode", "status", "finished_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "idx_dolt_import_repository_mode_status_finished_at",
        table_name="dolt_import",
    )
    op.drop_table("dolt_import")
