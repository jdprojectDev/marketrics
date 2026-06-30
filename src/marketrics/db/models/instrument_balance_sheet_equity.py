from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Enum, ForeignKey, Index, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from marketrics.db.base import Base
from marketrics.db.models.instrument import Instrument
from marketrics.db.models.period import FinancialPeriod


class InstrumentBalanceSheetEquity(Base):
    __tablename__ = "instrument_balance_sheet_equity"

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
    preferred_stock: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    common_stock: Mapped[Decimal | None] = mapped_column(Numeric(24, 0), nullable=True)
    capital_surplus: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    retained_earnings: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    other_equity: Mapped[Decimal | None] = mapped_column(Numeric(24, 0), nullable=True)
    treasury_stock: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    total_equity: Mapped[Decimal | None] = mapped_column(Numeric(24, 0), nullable=True)
    total_liabilities_and_equity: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    shares_outstanding: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    book_value_per_share: Mapped[Decimal | None] = mapped_column(
        Numeric(16, 2),
        nullable=True,
    )

    instrument: Mapped[Instrument] = relationship()

    __table_args__ = (
        Index(
            "idx_balance_sheet_equity_instrument_period_end_period",
            "instrument_id",
            "period_end_date",
            "period",
            unique=True,
        ),
    )
