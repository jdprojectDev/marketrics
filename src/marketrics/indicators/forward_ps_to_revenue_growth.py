from marketrics.indicators.helpers import indicator_value
from marketrics.indicators.types import (
    BaseIndicator,
    IndicatorField,
    IndicatorInput,
    IndicatorValue,
)


class ForwardPsToRevenueGrowthIndicator(BaseIndicator):
    name = "forward_ps_to_revenue_growth"

    def required_fields(self) -> tuple[IndicatorField, ...]:
        return (
            IndicatorField.PRICE,
            IndicatorField.SHARES_OUTSTANDING,
            IndicatorField.CURRENT_YEAR_SALES,
            IndicatorField.NEXT_YEAR_SALES,
        )

    def positive_fields(self) -> tuple[IndicatorField, ...]:
        return (
            IndicatorField.PRICE,
            IndicatorField.SHARES_OUTSTANDING,
            IndicatorField.NEXT_YEAR_SALES,
        )

    def greater_than_fields(self) -> tuple[tuple[IndicatorField, IndicatorField], ...]:
        return (
            (
                IndicatorField.NEXT_YEAR_SALES,
                IndicatorField.CURRENT_YEAR_SALES,
            ),
        )

    def calculate_value(self, data: IndicatorInput) -> IndicatorValue:
        revenue_growth = (
            data.next_year_sales - data.current_year_sales
        ) / data.current_year_sales
        forward_price_sales = (
            data.price * data.shares_outstanding
        ) / data.next_year_sales

        return indicator_value(
            self.name,
            data,
            forward_price_sales / revenue_growth,
        )
