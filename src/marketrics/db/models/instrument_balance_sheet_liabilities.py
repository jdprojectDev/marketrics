from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Enum, ForeignKey, Index, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from marketrics.db.base import Base
from marketrics.db.models.instrument import Instrument
from marketrics.db.models.period import FinancialPeriod


class InstrumentBalanceSheetLiabilities(Base):
    __tablename__ = "instrument_balance_sheet_liabilities"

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
    notes_payable: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    accounts_payable: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    current_portion_long_term_debt: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    current_portion_capital_leases: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    accrued_expenses: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    income_taxes_payable: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    other_current_liabilities: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    total_current_liabilities: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    mortgages: Mapped[Decimal | None] = mapped_column(Numeric(24, 0), nullable=True)
    deferred_taxes_or_income: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    convertible_debt: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    long_term_debt: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    non_current_capital_leases: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    other_non_current_liabilities: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    minority_interest: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )
    total_liabilities: Mapped[Decimal | None] = mapped_column(
        Numeric(24, 0),
        nullable=True,
    )

    instrument: Mapped[Instrument] = relationship()

    __table_args__ = (
        Index(
            "idx_balance_sheet_liabilities_instrument_period_end_period",
            "instrument_id",
            "period_end_date",
            "period",
            unique=True,
        ),
    )
