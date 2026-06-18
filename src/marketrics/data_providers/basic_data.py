from typing import Optional
from dataclasses import dataclass
from abc import abstractmethod

from marketrics.data_providers.provider import BaseProvider
from marketrics.db.models.instrument import Instrument


@dataclass
class BasicDataDTO:
    ticker: str
    name: Optional[str]
    sector: Optional[str]
    industry: Optional[str]
    description: Optional[str]


class BasicDataProvider(BaseProvider):
    @abstractmethod
    def fetch_basic_info(self, instrument: Instrument) -> BasicDataDTO:
        pass
