from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, Enum, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from marketrics.db.base import Base
from marketrics.db.models.data_import import DataImportStatus
from marketrics.db.models.instrument import Instrument


class DoltImportMode(StrEnum):
    SYNC = "sync"
    BACKFILL = "backfill"


class DoltImport(Base):
    __tablename__ = "dolt_import"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    repository: Mapped[str] = mapped_column(String(255), nullable=False)
    database_name: Mapped[str] = mapped_column(String(100), nullable=False)
    from_commit: Mapped[str | None] = mapped_column(String(64), nullable=True)
    to_commit: Mapped[str] = mapped_column(String(64), nullable=False)
    mode: Mapped[DoltImportMode] = mapped_column(
        Enum(
            DoltImportMode,
            values_callable=lambda enum_class: [item.value for item in enum_class],
            native_enum=False,
            length=20,
        ),
        nullable=False,
    )
    instrument_id: Mapped[int | None] = mapped_column(
        ForeignKey("instrument.id"),
        nullable=True,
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
    started_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    rows_added: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    rows_updated: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    rows_removed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    rows_skipped: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_message: Mapped[str | None] = mapped_column(String(255), nullable=True)

    instrument: Mapped[Instrument | None] = relationship()

    __table_args__ = (
        Index(
            "idx_dolt_import_repository_mode_status_finished_at",
            "repository",
            "mode",
            "status",
            "finished_at",
        ),
    )
