from marketrics.config import settings
from marketrics.data_providers.dolt.client import DoltClient
from marketrics.data_providers.dolt.config import DoltConnectionConfig
from marketrics.data_providers.dolt.repository import DoltRepositoryConfig


def create_dolt_client(repository: DoltRepositoryConfig) -> DoltClient:
    connection_config = DoltConnectionConfig(
        host=settings.DOLT_HOST,
        port=settings.DOLT_PORT,
        username=settings.DOLT_USER,
        password=settings.DOLT_PASSWORD,
        connect_timeout=settings.DOLT_CONNECT_TIMEOUT,
        read_timeout=settings.DOLT_READ_TIMEOUT,
        write_timeout=settings.DOLT_WRITE_TIMEOUT,
    )

    return DoltClient(connection_config, repository)
