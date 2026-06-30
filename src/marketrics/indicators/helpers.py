from decimal import Decimal

from marketrics.indicators.types import IndicatorInput, IndicatorValue


def indicator_value(
    name: str,
    data: IndicatorInput,
    value: Decimal,
) -> IndicatorValue:
    return IndicatorValue(
        name=name,
        value=value,
        date=data.date,
    )


def zero_if_none(value: Decimal | None) -> Decimal:
    return value or Decimal("0")
