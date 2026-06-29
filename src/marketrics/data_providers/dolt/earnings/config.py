from marketrics.data_providers.dolt.mapping import InstrumentTableMapping
from marketrics.data_providers.dolt.repository import DoltRepositoryConfig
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
)

EARNINGS_REPOSITORY = DoltRepositoryConfig(
    name="earnings",
    remote="post-no-preference/earnings",
    database="earnings",
    table_mappings=EARNINGS_TABLE_MAPPINGS,
    supported_exchanges=("NASDAQ", "NYSE"),
)
