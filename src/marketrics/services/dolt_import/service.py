from dataclasses import dataclass, field
from typing import Protocol

from marketrics.data_providers.dolt.client import DoltClient
from marketrics.data_providers.dolt.mapping import InstrumentTableMapping
from marketrics.data_providers.dolt.repository import DoltRepositoryConfig
from marketrics.db.repositories.dolt_import_repository import DoltImportRepository
from marketrics.services.dolt_import.instrument_resolver import InstrumentResolver
from marketrics.services.dolt_import.table_importer import (
    DoltImportStats,
    DoltTableImporter,
)


class DoltImportProgressReporter(Protocol):
    def table_started(
        self,
        mapping: InstrumentTableMapping,
        table_index: int,
        table_count: int,
    ) -> None:
        pass

    def table_finished(
        self,
        mapping: InstrumentTableMapping,
        table_index: int,
        table_count: int,
        stats: DoltImportStats,
    ) -> None:
        pass


class NullDoltImportProgressReporter:
    def table_started(
        self,
        mapping: InstrumentTableMapping,
        table_index: int,
        table_count: int,
    ) -> None:
        pass

    def table_finished(
        self,
        mapping: InstrumentTableMapping,
        table_index: int,
        table_count: int,
        stats: DoltImportStats,
    ) -> None:
        pass


@dataclass(frozen=True)
class DoltImportResult:
    repository: DoltRepositoryConfig
    from_commit: str | None
    to_commit: str
    stats: DoltImportStats = field(default_factory=DoltImportStats)
    up_to_date: bool = False


class DoltImportService:
    def __init__(
        self,
        client: DoltClient,
        import_repository: DoltImportRepository,
        instrument_resolver: InstrumentResolver,
        table_importer: DoltTableImporter,
        progress_reporter: DoltImportProgressReporter | None = None,
    ) -> None:
        self.client = client
        self.import_repository = import_repository
        self.instrument_resolver = instrument_resolver
        self.table_importer = table_importer
        self.progress_reporter = (
            progress_reporter or NullDoltImportProgressReporter()
        )

    def sync(self) -> DoltImportResult:
        self.client.connect()

        try:
            with self.import_repository.lock(self.client.repository.remote):
                return self._sync()
        finally:
            self.client.close()

    def _sync(self) -> DoltImportResult:
        self.client.pull()
        to_commit = self.client.get_head_commit()
        last_sync = self.import_repository.get_last_successful_sync(
            self.client.repository.remote
        )
        from_commit = None if last_sync is None else last_sync.to_commit

        if from_commit == to_commit:
            return DoltImportResult(
                repository=self.client.repository,
                from_commit=from_commit,
                to_commit=to_commit,
                up_to_date=True,
            )

        instruments = self.instrument_resolver.resolve(
            self.client.repository.supported_exchanges
        )
        dolt_import = self.import_repository.start_sync(
            repository=self.client.repository.remote,
            database_name=self.client.repository.database,
            from_commit=from_commit,
            to_commit=to_commit,
        )

        stats = DoltImportStats()
        try:
            table_count = len(self.client.repository.table_mappings)
            for table_index, mapping in enumerate(
                self.client.repository.table_mappings,
                start=1,
            ):
                self.progress_reporter.table_started(
                    mapping,
                    table_index,
                    table_count,
                )
                if from_commit is None:
                    table_stats = self.table_importer.backfill_table(
                        self.client,
                        mapping,
                        instruments,
                    )
                else:
                    table_stats = self.table_importer.import_table_diff(
                        self.client,
                        mapping,
                        instruments,
                        from_commit,
                        to_commit,
                    )

                stats.add(table_stats)
                self.progress_reporter.table_finished(
                    mapping,
                    table_index,
                    table_count,
                    table_stats,
                )

            self.import_repository.finish_success(
                dolt_import,
                rows_added=stats.rows_added,
                rows_updated=stats.rows_updated,
                rows_removed=stats.rows_removed,
                rows_skipped=stats.rows_skipped,
            )
        except Exception as error:
            self.import_repository.finish_failed(dolt_import, error)
            raise

        return DoltImportResult(
            repository=self.client.repository,
            from_commit=from_commit,
            to_commit=to_commit,
            stats=stats,
        )

    def backfill(self, ticker: str | None = None) -> DoltImportResult:
        self.client.connect()

        try:
            with self.import_repository.lock(self.client.repository.remote):
                return self._backfill(ticker)
        finally:
            self.client.close()

    def _backfill(self, ticker: str | None) -> DoltImportResult:
        self.client.pull()
        to_commit = self.client.get_head_commit()
        instruments = self.instrument_resolver.resolve(
            self.client.repository.supported_exchanges,
            ticker,
        )
        instrument_id = (
            next(iter(instruments.values()))
            if ticker is not None
            else None
        )
        dolt_import = self.import_repository.start_backfill(
            repository=self.client.repository.remote,
            database_name=self.client.repository.database,
            to_commit=to_commit,
            instrument_id=instrument_id,
        )

        stats = DoltImportStats()
        try:
            table_count = len(self.client.repository.table_mappings)
            for table_index, mapping in enumerate(
                self.client.repository.table_mappings,
                start=1,
            ):
                self.progress_reporter.table_started(
                    mapping,
                    table_index,
                    table_count,
                )
                table_stats = self.table_importer.backfill_table(
                    self.client,
                    mapping,
                    instruments,
                )
                stats.add(table_stats)
                self.progress_reporter.table_finished(
                    mapping,
                    table_index,
                    table_count,
                    table_stats,
                )

            self.import_repository.finish_success(
                dolt_import,
                rows_added=stats.rows_added,
                rows_updated=stats.rows_updated,
                rows_removed=stats.rows_removed,
                rows_skipped=stats.rows_skipped,
            )
        except Exception as error:
            self.import_repository.finish_failed(dolt_import, error)
            raise

        return DoltImportResult(
            repository=self.client.repository,
            from_commit=None,
            to_commit=to_commit,
            stats=stats,
        )
