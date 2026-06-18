import click
from marketrics.db.base import SessionLocal
from marketrics.services.instrument_price_data_service import InstrumentPriceDataService
from marketrics.data_providers.data_provider_factory import get_basic_data_provider, get_price_data_provider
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

    service = InstrumentPriceDataService(data_provider=get_price_data_provider())
    service.download_price_data(db_session, instrument)

    click.echo(f"Success! Updated: {instrument.name}")

    #except Exception as e:
    #    click.echo(f"Wystąpił błąd podczas pobierania danych: {e}", err=True)
    #finally:
    #    db_session.close()


if __name__ == '__main__':
    fetch_basic_data()