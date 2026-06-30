from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Enum, ForeignKey, Index, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from marketrics.db.base import Base
from marketrics.db.models.instrument import Instrument
from marketrics.db.models.period import FinancialPeriod


class InstrumentCashFlowStatement(Base):
    __tablename__ = "instrument_cash_flow_statement"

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
    net_income: Mapped[Decimal | None] = mapped_column(Numeric(24, 0), nullable=True)
    depreciation_amortization_and_depletion: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    net_change_from_assets: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    net_cash_from_discontinued_operations: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    other_operating_activities: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    net_cash_from_operating_activities: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    property_and_equipment: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    acquisition_of_subsidiaries: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    investments: Mapped[Decimal | None] = mapped_column(Numeric(24, 0), nullable=True)
    other_investing_activities: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    net_cash_from_investing_activities: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    issuance_of_capital_stock: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    issuance_of_debt: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    increase_short_term_debt: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    payment_of_dividends_and_other_distributions: Mapped[
        Decimal | None
    ] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    other_financing_activities: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    net_cash_from_financing_activities: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    effect_of_exchange_rate_changes: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    net_change_in_cash_and_equivalents: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    cash_at_beginning_of_period: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    cash_at_end_of_period: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    diluted_net_eps: Mapped[Decimal | None] = mapped_column(
        Numeric(16, 2),
        nullable=True,
    )

    instrument: Mapped[Instrument] = relationship()

    __table_args__ = (
        Index(
            "idx_cash_flow_statement_instrument_period_end_period",
            "instrument_id",
            "period_end_date",
            "period",
            unique=True,
        ),
    )
