from marketrics.data_providers.dolt.mapping import InstrumentTableMapping
from marketrics.data_providers.dolt.repository import DoltRepositoryConfig
from marketrics.db.models.instrument_balance_sheet_assets import (
    InstrumentBalanceSheetAssets,
)
from marketrics.db.models.instrument_balance_sheet_equity import (
    InstrumentBalanceSheetEquity,
)
from marketrics.db.models.instrument_balance_sheet_liabilities import (
    InstrumentBalanceSheetLiabilities,
)
from marketrics.db.models.instrument_cash_flow_statement import (
    InstrumentCashFlowStatement,
)
from marketrics.db.models.instrument_eps_estimate import InstrumentEpsEstimate
from marketrics.db.models.instrument_eps_history import InstrumentEpsHistory
from marketrics.db.models.instrument_income_statement import InstrumentIncomeStatement
from marketrics.db.models.instrument_sales_estimate import InstrumentSalesEstimate

EARNINGS_TABLE_MAPPINGS = (
    InstrumentTableMapping(
        source_table="eps_estimate",
        target_model=InstrumentEpsEstimate,
        columns={
            "date": "snapshot_date",
            "period": "period",
            "period_end_date": "period_end_date",
            "consensus": "consensus",
            "count": "analyst_count",
            "high": "high",
            "low": "low",
        },
        unique_columns=("instrument_id", "snapshot_date", "period"),
    ),
    InstrumentTableMapping(
        source_table="eps_history",
        target_model=InstrumentEpsHistory,
        columns={
            "period_end_date": "period_end_date",
            "reported": "reported",
            "estimate": "estimate",
        },
        unique_columns=("instrument_id", "period_end_date"),
    ),
    InstrumentTableMapping(
        source_table="sales_estimate",
        target_model=InstrumentSalesEstimate,
        columns={
            "date": "snapshot_date",
            "period": "period",
            "period_end_date": "period_end_date",
            "consensus": "consensus",
            "count": "analyst_count",
            "high": "high",
            "low": "low",
        },
        unique_columns=("instrument_id", "snapshot_date", "period"),
    ),
    InstrumentTableMapping(
        source_table="income_statement",
        target_model=InstrumentIncomeStatement,
        columns={
            "date": "period_end_date",
            "period": "period",
            "sales": "sales",
        },
        unique_columns=("instrument_id", "period_end_date", "period"),
    ),
    InstrumentTableMapping(
        source_table="balance_sheet_assets",
        target_model=InstrumentBalanceSheetAssets,
        columns={
            "date": "period_end_date",
            "period": "period",
            "cash_and_equivalents": "cash_and_equivalents",
            "receivables": "receivables",
            "notes_receivable": "notes_receivable",
            "inventories": "inventories",
            "other_current_assets": "other_current_assets",
            "total_current_assets": "total_current_assets",
            "net_property_and_equipment": "net_property_and_equipment",
            "investments_and_advances": "investments_and_advances",
            "other_non_current_assets": "other_non_current_assets",
            "deferred_charges": "deferred_charges",
            "intangibles": "intangibles",
            "deposits_and_other_assets": "deposits_and_other_assets",
            "total_assets": "total_assets",
        },
        unique_columns=("instrument_id", "period_end_date", "period"),
    ),
    InstrumentTableMapping(
        source_table="balance_sheet_equity",
        target_model=InstrumentBalanceSheetEquity,
        columns={
            "date": "period_end_date",
            "period": "period",
            "preferred_stock": "preferred_stock",
            "common_stock": "common_stock",
            "capital_surplus": "capital_surplus",
            "retained_earnings": "retained_earnings",
            "other_equity": "other_equity",
            "treasury_stock": "treasury_stock",
            "total_equity": "total_equity",
            "total_liabilities_and_equity": "total_liabilities_and_equity",
            "shares_outstanding": "shares_outstanding",
            "book_value_per_share": "book_value_per_share",
        },
        unique_columns=("instrument_id", "period_end_date", "period"),
    ),
    InstrumentTableMapping(
        source_table="balance_sheet_liabilities",
        target_model=InstrumentBalanceSheetLiabilities,
        columns={
            "date": "period_end_date",
            "period": "period",
            "notes_payable": "notes_payable",
            "accounts_payable": "accounts_payable",
            "current_portion_long_term_debt": "current_portion_long_term_debt",
            "current_portion_capital_leases": "current_portion_capital_leases",
            "accrued_expenses": "accrued_expenses",
            "income_taxes_payable": "income_taxes_payable",
            "other_current_liabilities": "other_current_liabilities",
            "total_current_liabilities": "total_current_liabilities",
            "mortgages": "mortgages",
            "deferred_taxes_or_income": "deferred_taxes_or_income",
            "convertible_debt": "convertible_debt",
            "long_term_debt": "long_term_debt",
            "non_current_capital_leases": "non_current_capital_leases",
            "other_non_current_liabilities": "other_non_current_liabilities",
            "minority_interest": "minority_interest",
            "total_liabilities": "total_liabilities",
        },
        unique_columns=("instrument_id", "period_end_date", "period"),
    ),
    InstrumentTableMapping(
        source_table="cash_flow_statement",
        target_model=InstrumentCashFlowStatement,
        columns={
            "date": "period_end_date",
            "period": "period",
            "net_income": "net_income",
            "depreciation_amortization_and_depletion": (
                "depreciation_amortization_and_depletion"
            ),
            "net_change_from_assets": "net_change_from_assets",
            "net_cash_from_discontinued_operations": (
                "net_cash_from_discontinued_operations"
            ),
            "other_operating_activities": "other_operating_activities",
            "net_cash_from_operating_activities": (
                "net_cash_from_operating_activities"
            ),
            "property_and_equipment": "property_and_equipment",
            "acquisition_of_subsidiaries": "acquisition_of_subsidiaries",
            "investments": "investments",
            "other_investing_activities": "other_investing_activities",
            "net_cash_from_investing_activities": (
                "net_cash_from_investing_activities"
            ),
            "issuance_of_capital_stock": "issuance_of_capital_stock",
            "issuance_of_debt": "issuance_of_debt",
            "increase_short_term_debt": "increase_short_term_debt",
            "payment_of_dividends_and_other_distributions": (
                "payment_of_dividends_and_other_distributions"
            ),
            "other_financing_activities": "other_financing_activities",
            "net_cash_from_financing_activities": (
                "net_cash_from_financing_activities"
            ),
            "effect_of_exchange_rate_changes": "effect_of_exchange_rate_changes",
            "net_change_in_cash_and_equivalents": (
                "net_change_in_cash_and_equivalents"
            ),
            "cash_at_beginning_of_period": "cash_at_beginning_of_period",
            "cash_at_end_of_period": "cash_at_end_of_period",
            "diluted_net_eps": "diluted_net_eps",
        },
        unique_columns=("instrument_id", "period_end_date", "period"),
    ),
)

EARNINGS_REPOSITORY = DoltRepositoryConfig(
    name="earnings",
    remote="post-no-preference/earnings",
    database="earnings",
    table_mappings=EARNINGS_TABLE_MAPPINGS,
    supported_exchanges=("NASDAQ", "NYSE"),
)
