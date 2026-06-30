from datetime import date
from decimal import Decimal

from sqlalchemy.dialects.mysql import insert
from sqlalchemy.orm import Session

from marketrics.db.models.indicator import Indicator as IndicatorModel
from marketrics.db.models.indicator_result import (
    IndicatorResult,
    IndicatorResultStatus,
)
from marketrics.db.models.instrument import Instrument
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
from marketrics.db.models.instrument_price import InstrumentPrice
from marketrics.db.models.instrument_sales_estimate import InstrumentSalesEstimate
from marketrics.db.models.period import EstimatePeriod, FinancialPeriod
from marketrics.indicators import DEFAULT_INDICATORS
from marketrics.indicators.types import Indicator, IndicatorInput, IndicatorValue


class IndicatorCalculationService:
    def __init__(
        self,
        db_session: Session,
        indicators: tuple[Indicator, ...] = DEFAULT_INDICATORS,
    ) -> None:
        self.session = db_session
        self.indicators = indicators

    def calculate_for_instrument(
        self,
        instrument: Instrument,
        calculation_date: date,
    ) -> tuple[IndicatorValue, ...]:
        data = self.build_input(instrument, calculation_date)
        results = tuple(
            self._calculate_indicator(indicator, data)
            for indicator in self.indicators
        )
        self.save_results(instrument, results)
        self.session.commit()
        return results

    def build_input(
        self,
        instrument: Instrument,
        calculation_date: date,
    ) -> IndicatorInput:
        latest_price = self._latest_price(instrument, calculation_date)
        latest_forward_eps = self._latest_forward_eps(
            instrument,
            calculation_date,
        )
        latest_current_year_sales = self._latest_sales_estimate(
            instrument,
            calculation_date,
            EstimatePeriod.CURRENT_YEAR,
        )
        latest_next_year_sales = self._latest_sales_estimate(
            instrument,
            calculation_date,
            EstimatePeriod.NEXT_YEAR,
        )
        latest_assets = self._latest_annual_statement(
            InstrumentBalanceSheetAssets,
            instrument,
            calculation_date,
        )
        latest_equity = self._latest_annual_statement(
            InstrumentBalanceSheetEquity,
            instrument,
            calculation_date,
        )
        latest_liabilities = self._latest_annual_statement(
            InstrumentBalanceSheetLiabilities,
            instrument,
            calculation_date,
        )
        latest_cash_flow = self._latest_annual_statement(
            InstrumentCashFlowStatement,
            instrument,
            calculation_date,
        )

        return IndicatorInput(
            instrument_id=instrument.id,
            ticker=instrument.ticker,
            date=calculation_date,
            price=None if latest_price is None else latest_price.adj_close,
            forward_eps=(
                None if latest_forward_eps is None else latest_forward_eps.consensus
            ),
            current_year_sales=(
                None
                if latest_current_year_sales is None
                else self._to_decimal(latest_current_year_sales.consensus)
            ),
            next_year_sales=(
                None
                if latest_next_year_sales is None
                else self._to_decimal(latest_next_year_sales.consensus)
            ),
            book_value_per_share=(
                None
                if latest_equity is None
                else latest_equity.book_value_per_share
            ),
            shares_outstanding=(
                None if latest_equity is None else latest_equity.shares_outstanding
            ),
            cash_and_equivalents=(
                None
                if latest_assets is None
                else latest_assets.cash_and_equivalents
            ),
            long_term_debt=(
                None
                if latest_liabilities is None
                else latest_liabilities.long_term_debt
            ),
            current_portion_long_term_debt=(
                None
                if latest_liabilities is None
                else latest_liabilities.current_portion_long_term_debt
            ),
            net_cash_from_operating_activities=(
                None
                if latest_cash_flow is None
                else latest_cash_flow.net_cash_from_operating_activities
            ),
        )

    def save_results(
        self,
        instrument: Instrument,
        results: tuple[IndicatorValue, ...],
    ) -> None:
        indicator_ids_by_name = self._get_indicator_ids_by_name()

        for result in results:
            indicator_id = indicator_ids_by_name[result.name]
            status = (
                IndicatorResultStatus.SUCCESS
                if result.value is not None
                else IndicatorResultStatus.EMPTY
            )
            statement = insert(IndicatorResult).values(
                indicator_id=indicator_id,
                instrument_id=instrument.id,
                date=result.date,
                value=result.value,
                status=status,
                reason=result.reason,
            )
            statement = statement.on_duplicate_key_update(
                value=statement.inserted.value,
                status=statement.inserted.status,
                reason=statement.inserted.reason,
            )
            self.session.execute(statement)

    def _calculate_indicator(
        self,
        indicator: Indicator,
        data: IndicatorInput,
    ) -> IndicatorValue:
        try:
            return indicator.calculate(data)
        except Exception as error:
            return IndicatorValue(
                name=indicator.name,
                value=None,
                date=data.date,
                reason=str(error),
            )

    def _get_indicator_ids_by_name(self) -> dict[str, int]:
        indicator_names = tuple(indicator.name for indicator in self.indicators)
        existing_indicators = (
            self.session.query(IndicatorModel)
            .filter(IndicatorModel.name.in_(indicator_names))
            .all()
        )
        ids_by_name = {
            indicator.name: indicator.id
            for indicator in existing_indicators
        }

        missing_names = tuple(
            indicator_name
            for indicator_name in indicator_names
            if indicator_name not in ids_by_name
        )
        for indicator_name in missing_names:
            indicator = IndicatorModel(name=indicator_name)
            self.session.add(indicator)
            self.session.flush()
            ids_by_name[indicator.name] = indicator.id

        return ids_by_name

    def _latest_price(
        self,
        instrument: Instrument,
        calculation_date: date,
    ) -> InstrumentPrice | None:
        return (
            self.session.query(InstrumentPrice)
            .filter(
                InstrumentPrice.instrument_id == instrument.id,
                InstrumentPrice.date <= calculation_date,
            )
            .order_by(InstrumentPrice.date.desc())
            .first()
        )

    def _latest_forward_eps(
        self,
        instrument: Instrument,
        calculation_date: date,
    ) -> InstrumentEpsEstimate | None:
        return (
            self.session.query(InstrumentEpsEstimate)
            .filter(
                InstrumentEpsEstimate.instrument_id == instrument.id,
                InstrumentEpsEstimate.snapshot_date <= calculation_date,
                InstrumentEpsEstimate.period == EstimatePeriod.NEXT_YEAR,
            )
            .order_by(InstrumentEpsEstimate.snapshot_date.desc())
            .first()
        )

    def _latest_sales_estimate(
        self,
        instrument: Instrument,
        calculation_date: date,
        period: EstimatePeriod,
    ) -> InstrumentSalesEstimate | None:
        return (
            self.session.query(InstrumentSalesEstimate)
            .filter(
                InstrumentSalesEstimate.instrument_id == instrument.id,
                InstrumentSalesEstimate.snapshot_date <= calculation_date,
                InstrumentSalesEstimate.period == period,
            )
            .order_by(InstrumentSalesEstimate.snapshot_date.desc())
            .first()
        )

    def _latest_annual_statement(
        self,
        model: type[
            InstrumentBalanceSheetAssets
            | InstrumentBalanceSheetEquity
            | InstrumentBalanceSheetLiabilities
            | InstrumentCashFlowStatement
        ],
        instrument: Instrument,
        calculation_date: date,
    ):
        return (
            self.session.query(model)
            .filter(
                model.instrument_id == instrument.id,
                model.period_end_date <= calculation_date,
                model.period == FinancialPeriod.YEAR,
            )
            .order_by(model.period_end_date.desc())
            .first()
        )

    @staticmethod
    def _to_decimal(value: int | Decimal | None) -> Decimal | None:
        if value is None:
            return None

        return Decimal(value)
