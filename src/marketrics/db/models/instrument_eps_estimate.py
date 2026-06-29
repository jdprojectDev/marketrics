from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Enum, ForeignKey, Index, Integer, Numeric, SmallInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship

from marketrics.db.base import Base
from marketrics.db.models.instrument import Instrument
from marketrics.db.models.period import EstimatePeriod


class InstrumentEpsEstimate(Base):
    __tablename__ = "instrument_eps_estimate"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    instrument_id: Mapped[int] = mapped_column(
        ForeignKey("instrument.id"),
        nullable=False,
    )
    snapshot_date: Mapped[date] = mapped_column(Date, nullable=False)
    period: Mapped[EstimatePeriod] = mapped_column(
        Enum(
            EstimatePeriod,
            values_callable=lambda enum_class: [item.value for item in enum_class],
            native_enum=False,
            length=30,
        ),
        nullable=False,
    )
    period_end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    consensus: Mapped[Decimal | None] = mapped_column(Numeric(7, 2), nullable=True)
    analyst_count: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    high: Mapped[Decimal | None] = mapped_column(Numeric(7, 2), nullable=True)
    low: Mapped[Decimal | None] = mapped_column(Numeric(7, 2), nullable=True)

    instrument: Mapped[Instrument] = relationship()

    __table_args__ = (
        Index(
            "idx_eps_estimate_instrument_snapshot_period",
            "instrument_id",
            "snapshot_date",
            "period",
            unique=True,
        ),
    )
