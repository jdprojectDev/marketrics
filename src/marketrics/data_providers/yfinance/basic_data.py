import yfinance as yf
from marketrics.data_providers.basic_data import BasicDataProvider, BasicDataDTO
from marketrics.data_providers.provider import Provider
from marketrics.db.models.instrument import Instrument
from marketrics.data_providers.yfinance.helpers import resolve_ticker

class YFinanceDataProvider(BasicDataProvider):
    def get_provider(self) -> Provider:
        return Provider.YFINANCE

    def fetch_basic_info(self, instrument: Instrument) -> BasicDataDTO:

        ticker = resolve_ticker(instrument)

        yticker = yf.Ticker(ticker)
        info = yticker.info

        return BasicDataDTO(
            ticker=ticker,
            name=info.get("longName"),
            sector=info.get("sector"),
            industry=info.get("industry"),
            description=info.get("longBusinessSummary")
        )
