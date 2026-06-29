from dataclasses import dataclass

from sqlalchemy import delete, tuple_
from sqlalchemy.dialects.mysql import insert
from sqlalchemy.orm import Session

from marketrics.data_providers.dolt.client import DoltClient
from marketrics.data_providers.dolt.mapping import InstrumentTableMapping


@dataclass
class DoltImportStats:
    rows_added: int = 0
    rows_updated: int = 0
    rows_removed: int = 0
    rows_skipped: int = 0

    def add(self, other: "DoltImportStats") -> None:
        self.rows_added += other.rows_added
        self.rows_updated += other.rows_updated
        self.rows_removed += other.rows_removed
        self.rows_skipped += other.rows_skipped


class DoltTableImporter:
    def __init__(self, db_session: Session, batch_size: int = 1000):
        if batch_size <= 0:
            raise ValueError("Batch size must be greater than zero.")

        self.session = db_session
        self.batch_size = batch_size

    def backfill_table(
        self,
        client: DoltClient,
        mapping: InstrumentTableMapping,
        instruments: dict[str, int],
    ) -> DoltImportStats:
        stats = DoltImportStats()
        if not instruments:
            return stats

        target_instrument = getattr(
            mapping.target_model,
            mapping.target_instrument_column,
        )

        try:
            self.session.execute(
                delete(mapping.target_model).where(
                    target_instrument.in_(instruments.values())
                )
            )

            for batch in client.iter_table_rows(
                mapping,
                list(instruments),
                self.batch_size,
            ):
                rows, skipped = self._map_source_rows(
                    mapping,
                    batch,
                    instruments,
                )
                self._upsert_rows(mapping, rows)
                stats.rows_added += len(rows)
                stats.rows_skipped += skipped

            self.session.commit()
            return stats
        except Exception:
            self.session.rollback()
            raise

    def import_table_diff(
        self,
        client: DoltClient,
        mapping: InstrumentTableMapping,
        instruments: dict[str, int],
        from_commit: str,
        to_commit: str,
    ) -> DoltImportStats:
        stats = DoltImportStats()
        if not instruments:
            return stats

        try:
            for batch in client.iter_table_diff(
                mapping,
                list(instruments),
                from_commit,
                to_commit,
                self.batch_size,
            ):
                added_rows: list[dict[str, object]] = []
                updated_rows: list[dict[str, object]] = []
                removed_rows: list[dict[str, object]] = []

                for change in batch:
                    diff_type = change["diff_type"]
                    if diff_type == "added":
                        target_row = self._map_diff_row(
                            mapping,
                            change,
                            "to",
                            instruments,
                        )
                        if target_row is None:
                            stats.rows_skipped += 1
                        else:
                            added_rows.append(target_row)
                    elif diff_type == "modified":
                        target_row = self._map_diff_row(
                            mapping,
                            change,
                            "to",
                            instruments,
                        )
                        if target_row is None:
                            stats.rows_skipped += 1
                        else:
                            updated_rows.append(target_row)
                    elif diff_type == "removed":
                        target_row = self._map_diff_row(
                            mapping,
                            change,
                            "from",
                            instruments,
                        )
                        if target_row is None:
                            stats.rows_skipped += 1
                        else:
                            removed_rows.append(target_row)
                    else:
                        raise ValueError(f"Unknown Dolt diff type: {diff_type}")

                self._upsert_rows(mapping, added_rows + updated_rows)
                self._delete_rows(mapping, removed_rows)
                stats.rows_added += len(added_rows)
                stats.rows_updated += len(updated_rows)
                stats.rows_removed += len(removed_rows)

            self.session.commit()
            return stats
        except Exception:
            self.session.rollback()
            raise

    @staticmethod
    def _map_source_rows(
        mapping: InstrumentTableMapping,
        source_rows: list[dict[str, object]],
        instruments: dict[str, int],
    ) -> tuple[list[dict[str, object]], int]:
        rows: list[dict[str, object]] = []
        skipped = 0

        for source_row in source_rows:
            target_row = DoltTableImporter._map_source_row(
                mapping,
                source_row,
                instruments,
            )
            if target_row is None:
                skipped += 1
            else:
                rows.append(target_row)

        return rows, skipped

    @staticmethod
    def _map_source_row(
        mapping: InstrumentTableMapping,
        source_row: dict[str, object],
        instruments: dict[str, int],
    ) -> dict[str, object] | None:
        source_symbol = source_row[mapping.source_symbol_column]
        if source_symbol is None:
            return None

        instrument_id = instruments.get(str(source_symbol).upper())
        if instrument_id is None:
            return None

        target_row: dict[str, object] = {
            mapping.target_instrument_column: instrument_id,
        }
        target_row.update(
            {
                target_column: source_row[source_column]
                for source_column, target_column in mapping.columns.items()
            }
        )

        return target_row

    @staticmethod
    def _map_diff_row(
        mapping: InstrumentTableMapping,
        change: dict[str, object],
        prefix: str,
        instruments: dict[str, int],
    ) -> dict[str, object] | None:
        source_columns = (
            mapping.source_symbol_column,
            *mapping.columns.keys(),
        )
        source_row = {
            column: change[f"{prefix}_{column}"]
            for column in source_columns
        }

        return DoltTableImporter._map_source_row(
            mapping,
            source_row,
            instruments,
        )

    def _upsert_rows(
        self,
        mapping: InstrumentTableMapping,
        rows: list[dict[str, object]],
    ) -> None:
        if not rows:
            return

        statement = insert(mapping.target_model).values(rows)
        update_columns = tuple(
            column
            for column in mapping.columns.values()
            if column not in mapping.unique_columns
        )
        if update_columns:
            statement = statement.on_duplicate_key_update(
                **{
                    column: statement.inserted[column]
                    for column in update_columns
                }
            )

        self.session.execute(statement)

    def _delete_rows(
        self,
        mapping: InstrumentTableMapping,
        rows: list[dict[str, object]],
    ) -> None:
        if not rows:
            return

        key_columns = tuple(
            getattr(mapping.target_model, column)
            for column in mapping.unique_columns
        )
        key_values = list(
            dict.fromkeys(
                tuple(row[column] for column in mapping.unique_columns)
                for row in rows
            )
        )
        statement = delete(mapping.target_model).where(
            tuple_(*key_columns).in_(key_values)
        )
        self.session.execute(statement)
