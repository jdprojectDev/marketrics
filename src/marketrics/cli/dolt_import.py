import click

from marketrics.data_providers.dolt.mapping import InstrumentTableMapping
from marketrics.data_providers.dolt.client_factory import create_dolt_client
from marketrics.data_providers.dolt.repositories import DOLT_REPOSITORIES
from marketrics.db.base import SessionLocal
from marketrics.db.repositories.dolt_import_repository import DoltImportRepository
from marketrics.services.dolt_import.instrument_resolver import InstrumentResolver
from marketrics.services.dolt_import.service import DoltImportService
from marketrics.services.dolt_import.table_importer import (
    DoltImportStats,
    DoltTableImporter,
)


class ClickDoltImportProgressReporter:
    def table_started(
        self,
        mapping: InstrumentTableMapping,
        table_index: int,
        table_count: int,
    ) -> None:
        click.echo(
            f"[{table_index}/{table_count}] Importing {mapping.source_table}..."
        )

    def table_finished(
        self,
        mapping: InstrumentTableMapping,
        table_index: int,
        table_count: int,
        stats: DoltImportStats,
    ) -> None:
        click.echo(
            f"[{table_index}/{table_count}] Imported {mapping.source_table}: "
            f"added={stats.rows_added}, updated={stats.rows_updated}, "
            f"removed={stats.rows_removed}, skipped={stats.rows_skipped}."
        )


@click.group()
def dolt_import() -> None:
    """Import data from Dolt repositories into Marketrics."""


@dolt_import.command()
@click.option(
    "--repository",
    type=click.Choice(tuple(DOLT_REPOSITORIES), case_sensitive=False),
    required=True,
    help="Dolt repository configuration to synchronize.",
)
def sync(repository: str) -> None:
    """Import changes since the last successful Dolt commit."""
    repository_config = DOLT_REPOSITORIES[repository]
    db_session = SessionLocal()

    try:
        service = DoltImportService(
            client=create_dolt_client(repository_config),
            import_repository=DoltImportRepository(db_session),
            instrument_resolver=InstrumentResolver(db_session),
            table_importer=DoltTableImporter(db_session),
            progress_reporter=ClickDoltImportProgressReporter(),
        )
        result = service.sync()

        if result.up_to_date:
            click.echo(
                f"Repository '{repository}' is up to date at {result.to_commit}."
            )
            return

        click.echo(
            _format_result(
                repository,
                result.to_commit,
                result.stats.rows_added,
                result.stats.rows_updated,
                result.stats.rows_removed,
                result.stats.rows_skipped,
            )
        )
    except click.ClickException:
        raise
    except Exception as error:
        raise click.ClickException(str(error)) from error
    finally:
        db_session.close()


@dolt_import.command()
@click.option(
    "--repository",
    type=click.Choice(tuple(DOLT_REPOSITORIES), case_sensitive=False),
    required=True,
    help="Dolt repository configuration to read from.",
)
@click.option(
    "--ticker",
    "-t",
    help="Import one ticker; omit to import all configured instruments.",
)
def backfill(repository: str, ticker: str | None) -> None:
    """Import complete Dolt history for selected instruments."""
    repository_config = DOLT_REPOSITORIES[repository]
    db_session = SessionLocal()

    try:
        service = DoltImportService(
            client=create_dolt_client(repository_config),
            import_repository=DoltImportRepository(db_session),
            instrument_resolver=InstrumentResolver(db_session),
            table_importer=DoltTableImporter(db_session),
            progress_reporter=ClickDoltImportProgressReporter(),
        )
        result = service.backfill(ticker)
        click.echo(
            _format_result(
                repository,
                result.to_commit,
                result.stats.rows_added,
                result.stats.rows_updated,
                result.stats.rows_removed,
                result.stats.rows_skipped,
            )
        )
    except Exception as error:
        raise click.ClickException(str(error)) from error
    finally:
        db_session.close()


def _format_result(
    repository: str,
    commit: str,
    rows_added: int,
    rows_updated: int,
    rows_removed: int,
    rows_skipped: int,
) -> str:
    return (
        f"Imported '{repository}' at {commit}: "
        f"added={rows_added}, updated={rows_updated}, "
        f"removed={rows_removed}, skipped={rows_skipped}."
    )


if __name__ == "__main__":
    dolt_import()
