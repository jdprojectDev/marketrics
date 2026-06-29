import datetime
import traceback

from sqlalchemy import select
from sqlalchemy.orm import Session

from marketrics.data_providers.provider import Provider
from marketrics.db.models.data_import import DataImport, DataImportType, DataImportStatus
from marketrics.db.models.data_provider import DataProvider
from marketrics.db.models.instrument import Instrument


def start_import(
    db: Session,
    instrument: Instrument,
    import_type: DataImportType,
    provider_type: Provider,
) -> DataImport:
    provider = db.scalar(
        select(DataProvider).where(DataProvider.name == provider_type.value)
    )
    if provider is None:
        raise ValueError(f"Unknown data provider: {provider_type.value}")

    data_import = DataImport(
        instrument=instrument,
        provider=provider,
        type=import_type,
        started_at=datetime.datetime.now(),
        status=DataImportStatus.RUNNING,
        rows_processed=0,
    )
    db.add(data_import)
    db.commit()
    db.refresh(data_import)

    return data_import


def failed_import(
    db: Session, data_import: DataImport, error: Exception
) -> None:
    stack_frames = traceback.extract_tb(error.__traceback__)

    data_import.status = DataImportStatus.FAILED
    data_import.finished_at = datetime.datetime.now()
    data_import.error_message = str(error)[:255]
    data_import.error_stack_trace = "\n".join(
        f"{frame.filename}:{frame.lineno} in {frame.name}"
        for frame in stack_frames
    )
    db.add(data_import)
    db.commit()


def finish_import(
    db: Session, data_import: DataImport, rows_processed: int
) -> None:
    data_import.status = DataImportStatus.SUCCESS
    data_import.finished_at = datetime.datetime.now()
    data_import.rows_processed = rows_processed
    db.add(data_import)
    db.commit()
