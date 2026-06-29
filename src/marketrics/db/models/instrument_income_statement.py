from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Enum, ForeignKey, Index, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from marketrics.db.base import Base
from marketrics.db.models.instrument import Instrument
from marketrics.db.models.period import FinancialPeriod


class InstrumentIncomeStatement(Base):
    __tablename__ = "instrument_income_statement"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    instrument_id: Mapped[int] = mapped_column(
        ForeignKey("instrument.id"),
        nullable=False,
    )
    period_end_date: Mapped[date] = mapped_column(Date, nullable=False)
    period: Mapped[FinancialPeriod] = mapped_column(
        Enum(
            FinancialPeriod,
            values_callable=lambda enum_class: [item.value for item in enum_class],
            native_enum=False,
            length=10,
        ),
        nullable=False,
    )
    sales: Mapped[Decimal | None] = mapped_column(Numeric(24, 0), nullable=True)

    instrument: Mapped[Instrument] = relationship()

    __table_args__ = (
        Index(
            "idx_income_statement_instrument_period_end_period",
            "instrument_id",
            "period_end_date",
            "period",
            unique=True,
        ),
    )
