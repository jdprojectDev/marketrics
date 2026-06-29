from sqlalchemy import select
from sqlalchemy.orm import Session

from marketrics.db.models.exchange import Exchange
from marketrics.db.models.instrument import Instrument


class InstrumentResolver:
    def __init__(self, db_session: Session):
        self.session = db_session

    def resolve(
        self,
        supported_exchanges: tuple[str, ...],
        ticker: str | None = None,
    ) -> dict[str, int]:
        if not supported_exchanges:
            raise ValueError("At least one supported exchange is required.")

        statement = (
            select(Instrument)
            .join(Exchange, Instrument.exchange_id == Exchange.id)
            .where(Exchange.name.in_(supported_exchanges))
        )
        if ticker is not None:
            statement = statement.where(Instrument.ticker == ticker.upper())

        instruments = self.session.scalars(statement).all()
        if ticker is not None and not instruments:
            raise ValueError(
                f"Unknown or unsupported instrument ticker: {ticker.upper()}"
            )

        resolved: dict[str, int] = {}
        for instrument in instruments:
            normalized_ticker = instrument.ticker.upper()
            if normalized_ticker in resolved:
                raise ValueError(
                    f"Ambiguous instrument ticker: {normalized_ticker}"
                )

            resolved[normalized_ticker] = instrument.id

        return resolved
