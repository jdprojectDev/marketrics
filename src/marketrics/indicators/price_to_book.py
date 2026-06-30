from marketrics.indicators.helpers import indicator_value
from marketrics.indicators.types import (
    BaseIndicator,
    IndicatorField,
    IndicatorInput,
    IndicatorValue,
)


class PriceToBookIndicator(BaseIndicator):
    name = "price_to_book"

    def required_fields(self) -> tuple[IndicatorField, ...]:
        return (
            IndicatorField.PRICE,
            IndicatorField.BOOK_VALUE_PER_SHARE,
        )

    def positive_fields(self) -> tuple[IndicatorField, ...]:
        return (
            IndicatorField.PRICE,
            IndicatorField.BOOK_VALUE_PER_SHARE,
        )

    def calculate_value(self, data: IndicatorInput) -> IndicatorValue:
        return indicator_value(
            self.name,
            data,
            data.price / data.book_value_per_share,
        )
