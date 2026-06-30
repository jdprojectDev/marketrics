from marketrics.indicators.helpers import indicator_value
from marketrics.indicators.types import (
    BaseIndicator,
    IndicatorField,
    IndicatorInput,
    IndicatorValue,
)


class ForwardPriceSalesIndicator(BaseIndicator):
    name = "forward_price_sales"

    def required_fields(self) -> tuple[IndicatorField, ...]:
        return (
            IndicatorField.PRICE,
            IndicatorField.SHARES_OUTSTANDING,
            IndicatorField.NEXT_YEAR_SALES,
        )

    def positive_fields(self) -> tuple[IndicatorField, ...]:
        return (
            IndicatorField.PRICE,
            IndicatorField.SHARES_OUTSTANDING,
            IndicatorField.NEXT_YEAR_SALES,
        )

    def calculate_value(self, data: IndicatorInput) -> IndicatorValue:
        market_cap = data.price * data.shares_outstanding

        return indicator_value(self.name, data, market_cap / data.next_year_sales)
