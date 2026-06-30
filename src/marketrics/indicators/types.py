from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import StrEnum
from typing import Protocol


class IndicatorField(StrEnum):
    PRICE = "price"
    FORWARD_EPS = "forward_eps"
    CURRENT_YEAR_SALES = "current_year_sales"
    NEXT_YEAR_SALES = "next_year_sales"
    BOOK_VALUE_PER_SHARE = "book_value_per_share"
    SHARES_OUTSTANDING = "shares_outstanding"
    CASH_AND_EQUIVALENTS = "cash_and_equivalents"
    LONG_TERM_DEBT = "long_term_debt"
    CURRENT_PORTION_LONG_TERM_DEBT = "current_portion_long_term_debt"
    NET_CASH_FROM_OPERATING_ACTIVITIES = "net_cash_from_operating_activities"


@dataclass(frozen=True)
class IndicatorInput:
    instrument_id: int
    ticker: str
    date: date
    price: Decimal | None = None
    forward_eps: Decimal | None = None
    current_year_sales: Decimal | None = None
    next_year_sales: Decimal | None = None
    book_value_per_share: Decimal | None = None
    shares_outstanding: Decimal | None = None
    cash_and_equivalents: Decimal | None = None
    long_term_debt: Decimal | None = None
    current_portion_long_term_debt: Decimal | None = None
    net_cash_from_operating_activities: Decimal | None = None


@dataclass(frozen=True)
class IndicatorValue:
    name: str
    value: Decimal | None
    date: date
    reason: str | None = None


class Indicator(Protocol):
    name: str

    def required_fields(self) -> tuple[IndicatorField, ...]:
        pass

    def positive_fields(self) -> tuple[IndicatorField, ...]:
        pass

    def greater_than_fields(self) -> tuple[tuple[IndicatorField, IndicatorField], ...]:
        pass

    def calculate(self, data: IndicatorInput) -> IndicatorValue:
        pass


class BaseIndicator(ABC):
    name: str

    @abstractmethod
    def required_fields(self) -> tuple[IndicatorField, ...]:
        pass

    def positive_fields(self) -> tuple[IndicatorField, ...]:
        return ()

    def greater_than_fields(self) -> tuple[tuple[IndicatorField, IndicatorField], ...]:
        return ()

    def calculate(self, data: IndicatorInput) -> IndicatorValue:
        missing_fields = self._missing_fields(data)
        if missing_fields:
            return IndicatorValue(
                name=self.name,
                value=None,
                date=data.date,
                reason=f"Missing required fields: {', '.join(missing_fields)}",
            )

        invalid_positive_fields = self._invalid_positive_fields(data)
        if invalid_positive_fields:
            return IndicatorValue(
                name=self.name,
                value=None,
                date=data.date,
                reason=(
                    "Fields must be greater than zero: "
                    f"{', '.join(invalid_positive_fields)}"
                ),
            )

        invalid_greater_than_fields = self._invalid_greater_than_fields(data)
        if invalid_greater_than_fields:
            return IndicatorValue(
                name=self.name,
                value=None,
                date=data.date,
                reason=(
                    "Fields must be greater than related fields: "
                    f"{', '.join(invalid_greater_than_fields)}"
                ),
            )

        return self.calculate_value(data)

    @abstractmethod
    def calculate_value(self, data: IndicatorInput) -> IndicatorValue:
        pass

    def _missing_fields(self, data: IndicatorInput) -> tuple[str, ...]:
        return tuple(
            field.value
            for field in self.required_fields()
            if getattr(data, field.value) is None
        )

    def _invalid_positive_fields(self, data: IndicatorInput) -> tuple[str, ...]:
        return tuple(
            field.value
            for field in self.positive_fields()
            if getattr(data, field.value) <= 0
        )

    def _invalid_greater_than_fields(self, data: IndicatorInput) -> tuple[str, ...]:
        return tuple(
            f"{left_field.value}>{right_field.value}"
            for left_field, right_field in self.greater_than_fields()
            if getattr(data, left_field.value) <= getattr(data, right_field.value)
        )
