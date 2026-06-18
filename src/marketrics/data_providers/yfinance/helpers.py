from marketrics.db.models.instrument import Instrument


def resolve_ticker(instrument: Instrument) -> str:
    if instrument.exchange.name == "GPW":
        return instrument.ticker + ".WA"

    return instrument.ticker
