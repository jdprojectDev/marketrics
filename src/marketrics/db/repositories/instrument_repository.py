from typing import Optional
from sqlalchemy.orm import Session, joinedload
from marketrics.db.models.instrument import Instrument


class InstrumentRepository:
    def __init__(self, db_session: Session):
        self.session = db_session

    def get_by_ticker_with_exchange(self, ticker: str) -> Optional[Instrument]:
        return (
            self.session.query(Instrument)
            .options(joinedload(Instrument.exchange))
            .filter(Instrument.ticker == ticker)
            .first()
        )

    def save(self, instrument: Instrument) -> Instrument:
        self.session.add(instrument)
        self.session.commit()
        self.session.refresh(instrument)
        return instrument