from enum import StrEnum
from abc import ABC, abstractmethod

class Provider(StrEnum):
    YFINANCE = "yfinance"

class BaseProvider(ABC):
    @abstractmethod
    def get_provider(self) -> Provider:
        pass