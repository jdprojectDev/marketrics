from abc import abstractmethod
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import StrEnum

from marketrics.data_providers.provider import BaseProvider
from marketrics.db.models.instrument import Instrument


class Period(StrEnum):
    ONE_DAY = "1d"
    FIVE_DAYS = "5d"
    ONE_MONTH = "1mo"
    THREE_MONTHS = "3mo"
    SIX_MONTHS = "6mo"
    ONE_YEAR = "1y"
    TWO_YEARS = "2y"
    FIVE_YEARS = "5y"
    TEN_YEARS = "10y"
    YEAR_TO_DATE = "ytd"
    MAX = "max"


@dataclass
class PriceDataDTO:
    date: date
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    adj_close: Decimal
    volume: int


class PriceDataProvider(BaseProvider):
    @abstractmethod
    def fetch_price_data(self, instrument: Instrument, period: Period) -> list[PriceDataDTO]:
        pass

    @abstractmethod
    def fetch_batch_price_data(
        self, instruments: list[Instrument], period: Period
    ) -> dict[Instrument, list[PriceDataDTO]]:
        pass
