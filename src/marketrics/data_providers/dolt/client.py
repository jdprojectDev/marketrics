import re
from collections.abc import Iterator

from pymysql.connections import Connection
from pymysql.cursors import DictCursor, SSDictCursor
from pymysql import connect as pymysql_connect

from marketrics.data_providers.dolt.config import DoltConnectionConfig
from marketrics.data_providers.dolt.mapping import InstrumentTableMapping
from marketrics.data_providers.dolt.repository import DoltRepositoryConfig


IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class DoltClient:
    def __init__(
            self,
            connection_config: DoltConnectionConfig,
            repository: DoltRepositoryConfig,
    ) -> None:
        self.connection_config = connection_config
        self.repository = repository
        self._connection: Connection | None = None

    def connect(self) -> None:
        self._connection = pymysql_connect(
            host=self.connection_config.host,
            port=self.connection_config.port,
            user=self.connection_config.username,
            password=self.connection_config.password,
            database=self.repository.database,
            autocommit=True,
            cursorclass=DictCursor,
            connect_timeout=self.connection_config.connect_timeout,
            read_timeout=self.connection_config.read_timeout,
            write_timeout=self.connection_config.write_timeout,
        )

    def _get_connection(self) -> Connection:
        if self._connection is None:
            raise RuntimeError("Dolt client is not connected.")

        return self._connection

    def pull(self) -> None:
        connection = self._get_connection()

        with connection.cursor() as cursor:
            cursor.execute("CALL DOLT_PULL('origin')")
            result = cursor.fetchone()

            while cursor.nextset():
                pass

        if result is None:
            raise RuntimeError("Dolt pull returned no result.")

        if "status" in result and result["status"] != 0:
            message = result.get("message") or "Unknown Dolt pull error."
            raise RuntimeError(f"Dolt pull failed: {message}")

        if "conflicts" in result and result["conflicts"] != 0:
            message = result.get("message") or "Dolt pull returned conflicts."
            raise RuntimeError(f"Dolt pull failed: {message}")

    def get_head_commit(self) -> str:
        connection = self._get_connection()

        with connection.cursor() as cursor:
            cursor.execute("SELECT HASHOF('HEAD') AS commit_hash")
            result = cursor.fetchone()

        if result is None or result["commit_hash"] is None:
            raise RuntimeError("Dolt HEAD commit could not be determined.")

        return str(result["commit_hash"])

    def iter_table_rows(
        self,
        mapping: InstrumentTableMapping,
        tickers: list[str],
        batch_size: int = 1000,
    ) -> Iterator[list[dict[str, object]]]:
        if batch_size <= 0:
            raise ValueError("Batch size must be greater than zero.")

        unique_tickers = tuple(dict.fromkeys(tickers))
        if not unique_tickers:
            return

        source_columns = tuple(
            dict.fromkeys((mapping.source_symbol_column, *mapping.columns.keys()))
        )
        quoted_columns = ", ".join(
            self._quote_identifier(column) for column in source_columns
        )
        quoted_table = self._quote_identifier(mapping.source_table)
        quoted_symbol_column = self._quote_identifier(mapping.source_symbol_column)
        placeholders = ", ".join(["%s"] * len(unique_tickers))
        query = (
            f"SELECT {quoted_columns} FROM {quoted_table} "
            f"WHERE {quoted_symbol_column} IN ({placeholders})"
        )

        connection = self._get_connection()
        with connection.cursor(SSDictCursor) as cursor:
            cursor.execute(query, unique_tickers)

            while batch := cursor.fetchmany(batch_size):
                yield batch

    def iter_table_diff(
        self,
        mapping: InstrumentTableMapping,
        tickers: list[str],
        from_commit: str,
        to_commit: str,
        batch_size: int = 1000,
    ) -> Iterator[list[dict[str, object]]]:
        if batch_size <= 0:
            raise ValueError("Batch size must be greater than zero.")

        unique_tickers = tuple(dict.fromkeys(tickers))
        if not unique_tickers:
            return

        source_columns = tuple(
            dict.fromkeys((mapping.source_symbol_column, *mapping.columns.keys()))
        )
        diff_columns = ["diff_type"]
        diff_columns.extend(f"from_{column}" for column in source_columns)
        diff_columns.extend(f"to_{column}" for column in source_columns)

        quoted_columns = ", ".join(
            self._quote_identifier(column) for column in diff_columns
        )
        quoted_table = self._quote_identifier(
            f"dolt_commit_diff_{mapping.source_table}"
        )
        from_symbol = self._quote_identifier(
            f"from_{mapping.source_symbol_column}"
        )
        to_symbol = self._quote_identifier(f"to_{mapping.source_symbol_column}")
        placeholders = ", ".join(["%s"] * len(unique_tickers))
        query = (
            f"SELECT {quoted_columns} FROM {quoted_table} "
            "WHERE `from_commit` = %s AND `to_commit` = %s "
            f"AND ({from_symbol} IN ({placeholders}) "
            f"OR {to_symbol} IN ({placeholders}))"
        )
        parameters = (
            from_commit,
            to_commit,
            *unique_tickers,
            *unique_tickers,
        )

        connection = self._get_connection()
        with connection.cursor(SSDictCursor) as cursor:
            cursor.execute(query, parameters)

            while batch := cursor.fetchmany(batch_size):
                yield batch

    @staticmethod
    def _quote_identifier(identifier: str) -> str:
        if IDENTIFIER_PATTERN.fullmatch(identifier) is None:
            raise ValueError(f"Invalid SQL identifier: {identifier}")

        return f"`{identifier}`"

    def close(self) -> None:
        if self._connection is not None:
            self._connection.close()
            self._connection = None
