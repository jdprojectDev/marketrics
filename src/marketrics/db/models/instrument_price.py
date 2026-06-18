from datetime import date
from sqlalchemy import BigInteger, Date, ForeignKey, Index, Integer, Numeric
from decimal import Decimal
from sqlalchemy.orm import Mapped, mapped_column, relationship
from marketrics.db.base import Base
from marketrics.db.models.instrument import Instrument

class InstrumentPrice(Base):
    __tablename__ = "instrument_price"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    instrument_id: Mapped[int] = mapped_column(
        ForeignKey("instrument.id"),
        nullable=False
    )

    date: Mapped[date] = mapped_column(Date, nullable=False)
    open: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    high: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    low: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    close: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    # price including dividends or splits
    adj_close: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    volume: Mapped[int] = mapped_column(BigInteger, nullable=False)

    instrument: Mapped[Instrument] = relationship()

    __table_args__ = (
        Index("idx_instrument_date", "instrument_id", "date", unique=True),
    )
