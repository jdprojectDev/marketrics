"""Add balance sheet and cash flow tables

Revision ID: 7f5a29b4c2d1
Revises: eed349d3b1ef
Create Date: 2026-06-29 09:55:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision: str = "7f5a29b4c2d1"
down_revision: Union[str, None] = "eed349d3b1ef"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _financial_period_column() -> sa.Column:
    return sa.Column(
        "period",
        sa.Enum(
            "Quarter",
            "Year",
            name="financialperiod",
            native_enum=False,
            length=10,
        ),
        nullable=False,
    )


def _decimal_column(name: str) -> sa.Column:
    return sa.Column(name, sa.Numeric(precision=24, scale=0), nullable=True)


def _create_common_index(index_name: str, table_name: str) -> None:
    op.create_index(
        index_name,
        table_name,
        ["instrument_id", "period_end_date", "period"],
        unique=True,
    )


def upgrade() -> None:
    op.create_table(
        "instrument_balance_sheet_assets",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("instrument_id", sa.Integer(), nullable=False),
        sa.Column("period_end_date", sa.Date(), nullable=False),
        _financial_period_column(),
        _decimal_column("cash_and_equivalents"),
        _decimal_column("receivables"),
        _decimal_column("notes_receivable"),
        _decimal_column("inventories"),
        _decimal_column("other_current_assets"),
        _decimal_column("total_current_assets"),
        _decimal_column("net_property_and_equipment"),
        _decimal_column("investments_and_advances"),
        _decimal_column("other_non_current_assets"),
        _decimal_column("deferred_charges"),
        _decimal_column("intangibles"),
        _decimal_column("deposits_and_other_assets"),
        _decimal_column("total_assets"),
        sa.ForeignKeyConstraint(["instrument_id"], ["instrument.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    _create_common_index(
        "idx_balance_sheet_assets_instrument_period_end_period",
        "instrument_balance_sheet_assets",
    )

    op.create_table(
        "instrument_balance_sheet_equity",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("instrument_id", sa.Integer(), nullable=False),
        sa.Column("period_end_date", sa.Date(), nullable=False),
        _financial_period_column(),
        _decimal_column("preferred_stock"),
        _decimal_column("common_stock"),
        _decimal_column("capital_surplus"),
        _decimal_column("retained_earnings"),
        _decimal_column("other_equity"),
        _decimal_column("treasury_stock"),
        _decimal_column("total_equity"),
        _decimal_column("total_liabilities_and_equity"),
        _decimal_column("shares_outstanding"),
        sa.Column("book_value_per_share", sa.Numeric(precision=16, scale=2), nullable=True),
        sa.ForeignKeyConstraint(["instrument_id"], ["instrument.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    _create_common_index(
        "idx_balance_sheet_equity_instrument_period_end_period",
        "instrument_balance_sheet_equity",
    )

    op.create_table(
        "instrument_balance_sheet_liabilities",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("instrument_id", sa.Integer(), nullable=False),
        sa.Column("period_end_date", sa.Date(), nullable=False),
        _financial_period_column(),
        _decimal_column("notes_payable"),
        _decimal_column("accounts_payable"),
        _decimal_column("current_portion_long_term_debt"),
        _decimal_column("current_portion_capital_leases"),
        _decimal_column("accrued_expenses"),
        _decimal_column("income_taxes_payable"),
        _decimal_column("other_current_liabilities"),
        _decimal_column("total_current_liabilities"),
        _decimal_column("mortgages"),
        _decimal_column("deferred_taxes_or_income"),
        _decimal_column("convertible_debt"),
        _decimal_column("long_term_debt"),
        _decimal_column("non_current_capital_leases"),
        _decimal_column("other_non_current_liabilities"),
        _decimal_column("minority_interest"),
        _decimal_column("total_liabilities"),
        sa.ForeignKeyConstraint(["instrument_id"], ["instrument.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    _create_common_index(
        "idx_balance_sheet_liabilities_instrument_period_end_period",
        "instrument_balance_sheet_liabilities",
    )

    op.create_table(
        "instrument_cash_flow_statement",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("instrument_id", sa.Integer(), nullable=False),
        sa.Column("period_end_date", sa.Date(), nullable=False),
        _financial_period_column(),
        _decimal_column("net_income"),
        _decimal_column("depreciation_amortization_and_depletion"),
        _decimal_column("net_change_from_assets"),
        _decimal_column("net_cash_from_discontinued_operations"),
        _decimal_column("other_operating_activities"),
        _decimal_column("net_cash_from_operating_activities"),
        _decimal_column("property_and_equipment"),
        _decimal_column("acquisition_of_subsidiaries"),
        _decimal_column("investments"),
        _decimal_column("other_investing_activities"),
        _decimal_column("net_cash_from_investing_activities"),
        _decimal_column("issuance_of_capital_stock"),
        _decimal_column("issuance_of_debt"),
        _decimal_column("increase_short_term_debt"),
        _decimal_column("payment_of_dividends_and_other_distributions"),
        _decimal_column("other_financing_activities"),
        _decimal_column("net_cash_from_financing_activities"),
        _decimal_column("effect_of_exchange_rate_changes"),
        _decimal_column("net_change_in_cash_and_equivalents"),
        _decimal_column("cash_at_beginning_of_period"),
        _decimal_column("cash_at_end_of_period"),
        sa.Column("diluted_net_eps", sa.Numeric(precision=16, scale=2), nullable=True),
        sa.ForeignKeyConstraint(["instrument_id"], ["instrument.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    _create_common_index(
        "idx_cash_flow_statement_instrument_period_end_period",
        "instrument_cash_flow_statement",
    )


def downgrade() -> None:
    op.drop_index(
        "idx_cash_flow_statement_instrument_period_end_period",
        table_name="instrument_cash_flow_statement",
    )
    op.drop_table("instrument_cash_flow_statement")
    op.drop_index(
        "idx_balance_sheet_liabilities_instrument_period_end_period",
        table_name="instrument_balance_sheet_liabilities",
    )
    op.drop_table("instrument_balance_sheet_liabilities")
    op.drop_index(
        "idx_balance_sheet_equity_instrument_period_end_period",
        table_name="instrument_balance_sheet_equity",
    )
    op.drop_table("instrument_balance_sheet_equity")
    op.drop_index(
        "idx_balance_sheet_assets_instrument_period_end_period",
        table_name="instrument_balance_sheet_assets",
    )
    op.drop_table("instrument_balance_sheet_assets")
