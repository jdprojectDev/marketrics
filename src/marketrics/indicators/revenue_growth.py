from marketrics.indicators.helpers import indicator_value
from marketrics.indicators.types import (
    BaseIndicator,
    IndicatorField,
    IndicatorInput,
    IndicatorValue,
)


class RevenueGrowthIndicator(BaseIndicator):
    name = "revenue_growth"

    def required_fields(self) -> tuple[IndicatorField, ...]:
        return (
            IndicatorField.CURRENT_YEAR_SALES,
            IndicatorField.NEXT_YEAR_SALES,
        )

    def positive_fields(self) -> tuple[IndicatorField, ...]:
        return (IndicatorField.CURRENT_YEAR_SALES,)

    def calculate_value(self, data: IndicatorInput) -> IndicatorValue:
        growth = (
            data.next_year_sales - data.current_year_sales
        ) / data.current_year_sales

        return indicator_value(self.name, data, growth)
