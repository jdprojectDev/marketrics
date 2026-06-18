from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from marketrics.db.base import Base
from marketrics.db.models.data_provider import DataProvider
from marketrics.db.models.instrument import Instrument


class DataImportStatus(StrEnum):
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"


class DataImportType(StrEnum):
    BASIC_DATA = "basic_data"
    PRICE_DATA = "price_data"


class DataImport(Base):
    __tablename__ = "data_import"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    instrument_id: Mapped[int] = mapped_column(
        ForeignKey("instrument.id"),
        nullable=False,
    )
    provider_id: Mapped[int] = mapped_column(
        ForeignKey("data_provider.id"),
        nullable=False,
    )

    started_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    type: Mapped[DataImportType] = mapped_column(
        Enum(
            DataImportType,
            values_callable=lambda enum_class: [item.value for item in enum_class],
            native_enum=False,
            length=30,
        ),
        nullable=False,
    )
    status: Mapped[DataImportStatus] = mapped_column(
        Enum(
            DataImportStatus,
            values_callable=lambda enum_class: [item.value for item in enum_class],
            native_enum=False,
            length=30,
        ),
        nullable=False,
    )
    rows_processed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_message: Mapped[str | None] = mapped_column(String(255), nullable=True)
    error_stack_trace: Mapped[str | None] = mapped_column(Text, nullable=True)

    instrument: Mapped[Instrument] = relationship()
    provider: Mapped[DataProvider] = relationship()
