from sqlalchemy.orm import Session
from sqlalchemy.dialects.mysql import insert

from marketrics.data_providers.price_data import Period, PriceDataProvider
from marketrics.db.models.data_import import DataImportType
from marketrics.db.models.instrument import Instrument
from marketrics.db.models.instrument_price import InstrumentPrice
from marketrics.services.data_import_service import (
    failed_import,
    finish_import,
    start_import,
)


class InstrumentPriceDataService:
    def __init__(self, data_provider: PriceDataProvider):
        self.data_provider = data_provider

    def download_price_data(self, db: Session, instrument: Instrument) -> int:
        data_import = start_import(
            db,
            instrument,
            DataImportType.PRICE_DATA,
            self.data_provider.get_provider(),
        )

        try:
            prices = self.data_provider.fetch_price_data(instrument, Period.MAX)
            rows = [
                {
                    "instrument_id": instrument.id,
                    "date": price.date,
                    "open": price.open,
                    "high": price.high,
                    "low": price.low,
                    "close": price.close,
                    "adj_close": price.adj_close,
                    "volume": price.volume,
                }
                for price in prices
            ]

            if rows:
                statement = insert(InstrumentPrice).values(rows)
                statement = statement.on_duplicate_key_update(
                    open=statement.inserted.open,
                    high=statement.inserted.high,
                    low=statement.inserted.low,
                    close=statement.inserted.close,
                    adj_close=statement.inserted.adj_close,
                    volume=statement.inserted.volume,
                )
                db.execute(statement)
                db.commit()

            finish_import(db, data_import, rows_processed=len(rows))
            return len(rows)
        except Exception as error:
            db.rollback()
            failed_import(db, data_import, error)
            raise
