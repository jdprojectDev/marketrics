from marketrics.indicators.ev_to_operating_cash_flow import (
    EvToOperatingCashFlowIndicator,
)
from marketrics.indicators.forward_price_sales import ForwardPriceSalesIndicator
from marketrics.indicators.forward_ps_to_revenue_growth import (
    ForwardPsToRevenueGrowthIndicator,
)
from marketrics.indicators.forward_earnings_yield import (
    ForwardEarningsYieldIndicator,
)
from marketrics.indicators.price_to_book import PriceToBookIndicator
from marketrics.indicators.revenue_growth import RevenueGrowthIndicator
from marketrics.indicators.types import Indicator, IndicatorInput, IndicatorValue


DEFAULT_INDICATORS: tuple[Indicator, ...] = (
    ForwardEarningsYieldIndicator(),
    PriceToBookIndicator(),
    EvToOperatingCashFlowIndicator(),
    RevenueGrowthIndicator(),
    ForwardPriceSalesIndicator(),
    ForwardPsToRevenueGrowthIndicator(),
)


def calculate_indicators(
    data: IndicatorInput,
    indicators: tuple[Indicator, ...] = DEFAULT_INDICATORS,
) -> tuple[IndicatorValue, ...]:
    return tuple(indicator.calculate(data) for indicator in indicators)
