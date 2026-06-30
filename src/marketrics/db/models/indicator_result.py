from datetime import date
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import Date, Enum, ForeignKey, Index, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from marketrics.db.base import Base
from marketrics.db.models.indicator import Indicator
from marketrics.db.models.instrument import Instrument


class IndicatorResultStatus(StrEnum):
    SUCCESS = "success"
    EMPTY = "empty"
    FAILED = "failed"


class IndicatorResult(Base):
    __tablename__ = "indicator_result"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    indicator_id: Mapped[int] = mapped_column(
        ForeignKey("indicator.id"),
        nullable=False,
    )
    instrument_id: Mapped[int] = mapped_column(
        ForeignKey("instrument.id"),
        nullable=False,
    )
    date: Mapped[date] = mapped_column(Date, nullable=False)
    value: Mapped[Decimal | None] = mapped_column(Numeric(24, 8), nullable=True)
    status: Mapped[IndicatorResultStatus] = mapped_column(
        Enum(
            IndicatorResultStatus,
            values_callable=lambda enum_class: [item.value for item in enum_class],
            native_enum=False,
            length=20,
        ),
        nullable=False,
    )
    reason: Mapped[str | None] = mapped_column(String(255), nullable=True)

    indicator: Mapped[Indicator] = relationship()
    instrument: Mapped[Instrument] = relationship()

    __table_args__ = (
        Index(
            "idx_indicator_result_indicator_instrument_date",
            "indicator_id",
            "instrument_id",
            "date",
            unique=True,
        ),
        Index(
            "idx_indicator_result_instrument_date",
            "instrument_id",
            "date",
            unique=False,
        ),
    )
