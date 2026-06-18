from sqlalchemy.orm import Session

from marketrics.data_providers.basic_data import BasicDataProvider
from marketrics.db.models.data_import import DataImportType
from marketrics.db.models.instrument import Instrument
from marketrics.services.data_import_service import (
    failed_import,
    finish_import,
    start_import,
)


class InstrumentBasicDataService:
    def __init__(self, data_provider: BasicDataProvider):
        self.data_provider = data_provider

    def update_instrument_basic_data(
        self, db: Session, instrument: Instrument
    ) -> Instrument:
        data_import = start_import(
            db,
            instrument,
            DataImportType.BASIC_DATA,
            self.data_provider.get_provider(),
        )

        try:
            dto = self.data_provider.fetch_basic_info(instrument)
            instrument.name = dto.name
            instrument.sector = dto.sector
            instrument.industry = dto.industry

            db.add(instrument)
            db.commit()
            db.refresh(instrument)

            finish_import(db, data_import, rows_processed=1)
        except Exception as error:
            db.rollback()
            failed_import(db, data_import, error)
            raise

        return instrument
