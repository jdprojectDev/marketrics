from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Enum, ForeignKey, Index, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from marketrics.db.base import Base
from marketrics.db.models.instrument import Instrument
from marketrics.db.models.period import FinancialPeriod


class InstrumentBalanceSheetAssets(Base):
    __tablename__ = "instrument_balance_sheet_assets"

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
    cash_and_equivalents: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    receivables: Mapped[Decimal | None] = mapped_column(Numeric(24, 0), nullable=True)
    notes_receivable: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    inventories: Mapped[Decimal | None] = mapped_column(Numeric(24, 0), nullable=True)
    other_current_assets: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    total_current_assets: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    net_property_and_equipment: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    investments_and_advances: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    other_non_current_assets: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    deferred_charges: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    intangibles: Mapped[Decimal | None] = mapped_column(Numeric(24, 0), nullable=True)
    deposits_and_other_assets: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    total_assets: Mapped[Decimal | None] = mapped_column(Numeric(24, 0), nullable=True)

    instrument: Mapped[Instrument] = relationship()

    __table_args__ = (
        Index(
            "idx_balance_sheet_assets_instrument_period_end_period",
            "instrument_id",
            "period_end_date",
            "period",
            unique=True,
        ),
    )
