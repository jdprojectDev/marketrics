from datetime import date, datetime
from decimal import Decimal

import pandas as pd
import yfinance as yf

from marketrics.data_providers.price_data import Period, PriceDataDTO, PriceDataProvider
from marketrics.data_providers.provider import Provider
from marketrics.data_providers.yfinance.helpers import resolve_ticker
from marketrics.db.models.instrument import Instrument


PRICE_PRECISION = Decimal("0.0001")
REQUIRED_PRICE_COLUMNS = ("Open", "High", "Low", "Close", "Adj Close", "Volume")


class YFinancePriceDataProvider(PriceDataProvider):
    def get_provider(self) -> Provider:
        return Provider.YFINANCE

    def fetch_price_data(
        self, instrument: Instrument, period: Period
    ) -> list[PriceDataDTO]:
        ticker = resolve_ticker(instrument)

        price_data = yf.download(
            tickers=ticker,
            period=period.value,
            interval="1d",
            auto_adjust=False,
            progress=False,
            multi_level_index=False,
        )

        if price_data is None or price_data.empty:
            return []

        return self._map_dataframe_to_dtos(price_data)

    def fetch_batch_price_data(
        self, instruments: list[Instrument], period: Period
    ) -> dict[Instrument, list[PriceDataDTO]]:
        if not instruments:
            return {}

        tickers = list(dict.fromkeys(resolve_ticker(item) for item in instruments))
        downloaded_data = yf.download(
            tickers=tickers,
            period=period.value,
            interval="1d",
            group_by="ticker",
            auto_adjust=False,
            progress=False,
            multi_level_index=True,
        )

        if downloaded_data is None or downloaded_data.empty:
            return {instrument: [] for instrument in instruments}

        prices_by_instrument: dict[Instrument, list[PriceDataDTO]] = {}

        for instrument in instruments:
            ticker = resolve_ticker(instrument)

            try:
                ticker_data = downloaded_data[ticker]
            except KeyError:
                prices_by_instrument[instrument] = []
                continue

            prices_by_instrument[instrument] = self._map_dataframe_to_dtos(
                ticker_data
            )

        return prices_by_instrument

    def _map_dataframe_to_dtos(
        self, price_data: pd.DataFrame
    ) -> list[PriceDataDTO]:
        complete_price_data = price_data.dropna(
            subset=list(REQUIRED_PRICE_COLUMNS)
        )

        return [
            self._map_row_to_dto(index, row)
            for index, row in complete_price_data.iterrows()
        ]

    def _map_row_to_dto(
        self, index: object, row: pd.Series
    ) -> PriceDataDTO:
        return PriceDataDTO(
            date=self._to_date(index),
            open=self._to_decimal(row["Open"]),
            high=self._to_decimal(row["High"]),
            low=self._to_decimal(row["Low"]),
            close=self._to_decimal(row["Close"]),
            adj_close=self._to_decimal(row["Adj Close"]),
            volume=int(row["Volume"]),
        )

    @staticmethod
    def _to_date(value: object) -> date:
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, date):
            return value

        return pd.Timestamp(value).date()

    @staticmethod
    def _to_decimal(value: object) -> Decimal:
        return Decimal(str(value)).quantize(PRICE_PRECISION)
