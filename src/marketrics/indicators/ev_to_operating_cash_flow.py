from marketrics.indicators.helpers import indicator_value, zero_if_none
from marketrics.indicators.types import (
    BaseIndicator,
    IndicatorField,
    IndicatorInput,
    IndicatorValue,
)


class EvToOperatingCashFlowIndicator(BaseIndicator):
    name = "ev_to_operating_cash_flow"

    def required_fields(self) -> tuple[IndicatorField, ...]:
        return (
            IndicatorField.PRICE,
            IndicatorField.SHARES_OUTSTANDING,
            IndicatorField.CASH_AND_EQUIVALENTS,
            IndicatorField.LONG_TERM_DEBT,
            IndicatorField.CURRENT_PORTION_LONG_TERM_DEBT,
            IndicatorField.NET_CASH_FROM_OPERATING_ACTIVITIES,
        )

    def positive_fields(self) -> tuple[IndicatorField, ...]:
        return (
            IndicatorField.PRICE,
            IndicatorField.SHARES_OUTSTANDING,
            IndicatorField.NET_CASH_FROM_OPERATING_ACTIVITIES,
        )

    def calculate_value(self, data: IndicatorInput) -> IndicatorValue:
        market_cap = data.price * data.shares_outstanding
        debt = zero_if_none(data.long_term_debt) + zero_if_none(
            data.current_portion_long_term_debt
        )
        enterprise_value = market_cap + debt - data.cash_and_equivalents

        return indicator_value(
            self.name,
            data,
            enterprise_value / data.net_cash_from_operating_activities,
        )
