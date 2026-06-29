from dataclasses import dataclass

from marketrics.data_providers.dolt.mapping import InstrumentTableMapping


@dataclass(frozen=True)
class DoltRepositoryConfig:
    name: str
    remote: str
    database: str
    table_mappings: tuple[InstrumentTableMapping, ...]
    supported_exchanges: tuple[str, ...]
