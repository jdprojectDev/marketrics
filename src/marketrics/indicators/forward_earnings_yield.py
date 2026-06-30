from marketrics.indicators.helpers import indicator_value
from marketrics.indicators.types import (
    BaseIndicator,
    IndicatorField,
    IndicatorInput,
    IndicatorValue,
)


class ForwardEarningsYieldIndicator(BaseIndicator):
    name = "forward_earnings_yield"

    def required_fields(self) -> tuple[IndicatorField, ...]:
        return (IndicatorField.FORWARD_EPS, IndicatorField.PRICE)

    def positive_fields(self) -> tuple[IndicatorField, ...]:
        return (IndicatorField.PRICE,)

    def calculate_value(self, data: IndicatorInput) -> IndicatorValue:
        return indicator_value(self.name, data, data.forward_eps / data.price)
