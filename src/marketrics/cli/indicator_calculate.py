from datetime import date

import click

from marketrics.db.base import SessionLocal
from marketrics.db.repositories.instrument_repository import InstrumentRepository
from marketrics.services.indicator_calculation_service import (
    IndicatorCalculationService,
)


@click.command()
@click.option(
    "--ticker",
    "-t",
    required=True,
    help="Instrument ticker to calculate indicators for.",
)
@click.option(
    "--date",
    "calculation_date",
    required=True,
    callback=lambda _ctx, _param, value: date.fromisoformat(value),
    help="Indicator calculation date in YYYY-MM-DD format.",
)
def calculate(ticker: str, calculation_date: date) -> None:
    """Calculate and store indicators for one instrument and date."""
    db_session = SessionLocal()

    try:
        repository = InstrumentRepository(db_session)
        instrument = repository.get_by_ticker_with_exchange(ticker)

        if instrument is None:
            raise click.ClickException(f"Cannot find instrument {ticker}")

        service = IndicatorCalculationService(db_session)
        results = service.calculate_for_instrument(instrument, calculation_date)

        for result in results:
            if result.value is None:
                click.echo(f"{result.name}: empty ({result.reason})")
            else:
                click.echo(f"{result.name}: {result.value}")
    except ValueError as error:
        raise click.ClickException(str(error)) from error
    finally:
        db_session.close()


if __name__ == "__main__":
    calculate()
