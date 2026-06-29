from marketrics.data_providers.dolt.earnings.config import EARNINGS_REPOSITORY
from marketrics.data_providers.dolt.repository import DoltRepositoryConfig


DOLT_REPOSITORIES: dict[str, DoltRepositoryConfig] = {
    EARNINGS_REPOSITORY.name: EARNINGS_REPOSITORY,
}
