from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime
from hashlib import sha256

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from marketrics.db.models.data_import import DataImportStatus
from marketrics.db.models.dolt_import import DoltImport, DoltImportMode


class DoltImportRepository:
    def __init__(self, db_session: Session):
        self.session = db_session

    @contextmanager
    def lock(self, repository: str) -> Iterator[None]:
        lock_hash = sha256(repository.encode()).hexdigest()[:40]
        lock_name = f"marketrics:dolt:{lock_hash}"
        bind = self.session.get_bind()

        with bind.connect() as connection:
            acquired = connection.scalar(
                text("SELECT GET_LOCK(:lock_name, 0)"),
                {"lock_name": lock_name},
            )
            if acquired != 1:
                raise RuntimeError(
                    f"Dolt import is already running for {repository}."
                )

            try:
                yield
            finally:
                connection.execute(
                    text("SELECT RELEASE_LOCK(:lock_name)"),
                    {"lock_name": lock_name},
                )

    def get_last_successful_sync(self, repository: str) -> DoltImport | None:
        statement = (
            select(DoltImport)
            .where(
                DoltImport.repository == repository,
                DoltImport.mode == DoltImportMode.SYNC,
                DoltImport.status == DataImportStatus.SUCCESS,
            )
            .order_by(DoltImport.finished_at.desc(), DoltImport.id.desc())
            .limit(1)
        )

        return self.session.scalar(statement)

    def start_sync(
        self,
        repository: str,
        database_name: str,
        from_commit: str | None,
        to_commit: str,
    ) -> DoltImport:
        dolt_import = DoltImport(
            repository=repository,
            database_name=database_name,
            from_commit=from_commit,
            to_commit=to_commit,
            mode=DoltImportMode.SYNC,
            status=DataImportStatus.RUNNING,
            started_at=datetime.now(),
            rows_added=0,
            rows_updated=0,
            rows_removed=0,
            rows_skipped=0,
        )
        self.session.add(dolt_import)
        self.session.commit()
        self.session.refresh(dolt_import)

        return dolt_import

    def start_backfill(
        self,
        repository: str,
        database_name: str,
        to_commit: str,
        instrument_id: int | None,
    ) -> DoltImport:
        dolt_import = DoltImport(
            repository=repository,
            database_name=database_name,
            from_commit=None,
            to_commit=to_commit,
            mode=DoltImportMode.BACKFILL,
            instrument_id=instrument_id,
            status=DataImportStatus.RUNNING,
            started_at=datetime.now(),
            rows_added=0,
            rows_updated=0,
            rows_removed=0,
            rows_skipped=0,
        )
        self.session.add(dolt_import)
        self.session.commit()
        self.session.refresh(dolt_import)

        return dolt_import

    def finish_success(
        self,
        dolt_import: DoltImport,
        rows_added: int,
        rows_updated: int,
        rows_removed: int,
        rows_skipped: int,
    ) -> None:
        dolt_import.status = DataImportStatus.SUCCESS
        dolt_import.finished_at = datetime.now()
        dolt_import.rows_added = rows_added
        dolt_import.rows_updated = rows_updated
        dolt_import.rows_removed = rows_removed
        dolt_import.rows_skipped = rows_skipped
        self.session.add(dolt_import)
        self.session.commit()

    def finish_failed(self, dolt_import: DoltImport, error: Exception) -> None:
        self.session.rollback()
        dolt_import.status = DataImportStatus.FAILED
        dolt_import.finished_at = datetime.now()
        dolt_import.error_message = str(error)[:255]
        self.session.add(dolt_import)
        self.session.commit()
