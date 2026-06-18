from marketrics.data_providers.price_data import PriceDataProvider
from marketrics.data_providers.yfinance.basic_data import YFinanceDataProvider
from marketrics.data_providers.basic_data import BasicDataProvider
from marketrics.data_providers.yfinance.price_data import YFinancePriceDataProvider


def get_basic_data_provider() -> BasicDataProvider:
    return YFinanceDataProvider()


def get_price_data_provider() -> PriceDataProvider:
    return YFinancePriceDataProvider()
