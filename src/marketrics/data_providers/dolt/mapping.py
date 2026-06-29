from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class InstrumentTableMapping:
    source_table: str
    target_model: type[Any]
    columns: dict[str, str]
    unique_columns: tuple[str, ...]
    source_symbol_column: str = "act_symbol"
    target_instrument_column: str = "instrument_id"
