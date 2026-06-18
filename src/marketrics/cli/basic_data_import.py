import click
from marketrics.db.base import SessionLocal
from marketrics.services.instrument_basic_data_service import InstrumentBasicDataService
from marketrics.data_providers.data_provider_factory import get_basic_data_provider
from marketrics.db.repositories.instrument_repository import InstrumentRepository


@click.command()
@click.option('--ticker', '-t', required=True, help='Ticker spółki do zaktualizowania (np. PKO, AAPL)')
def fetch_basic_data(ticker: str):
    click.echo(f"Start downloading: {ticker}...")

    db_session = SessionLocal()

    #try:

    repository = InstrumentRepository(db_session)
    instrument = repository.get_by_ticker_with_exchange(ticker)

    if not instrument:
        click.echo(f"Cannot find instrument {ticker}")
        return

    service = InstrumentBasicDataService(data_provider=get_basic_data_provider())
    updated_instrument = service.update_instrument_basic_data(db_session, instrument)

    click.echo(f"Success! Updated: {updated_instrument.name} ({updated_instrument.sector})")

    #except Exception as e:
    #    click.echo(f"Wystąpił błąd podczas pobierania danych: {e}", err=True)
    #finally:
    #    db_session.close()


if __name__ == '__main__':
    fetch_basic_data()