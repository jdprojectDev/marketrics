from datetime import date
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Index, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from marketrics.db.base import Base
from marketrics.db.models.instrument import Instrument


class InstrumentEpsHistory(Base):
    __tablename__ = "instrument_eps_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    instrument_id: Mapped[int] = mapped_column(
        ForeignKey("instrument.id"),
        nullable=False,
    )
    period_end_date: Mapped[date] = mapped_column(Date, nullable=False)
    reported: Mapped[Decimal | None] = mapped_column(Numeric(16, 2), nullable=True)
    estimate: Mapped[Decimal | None] = mapped_column(Numeric(16, 2), nullable=True)

    instrument: Mapped[Instrument] = relationship()

    __table_args__ = (
        Index(
            "idx_eps_history_instrument_period_end",
            "instrument_id",
            "period_end_date",
            unique=True,
        ),
    )
