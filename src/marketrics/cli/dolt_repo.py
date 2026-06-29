import os
import shutil
import subprocess
from pathlib import Path

import click

from marketrics.data_providers.dolt.repositories import DOLT_REPOSITORIES
from marketrics.data_providers.dolt.repository import DoltRepositoryConfig


DEFAULT_DATA_ROOT = "var/dolt"
DEFAULT_DOLT_USER_NAME = "Marketrics Importer"
DEFAULT_DOLT_USER_EMAIL = "marketrics@example.local"


@click.group()
def dolt_repo() -> None:
    """Manage local Dolt repositories used by Marketrics."""


@dolt_repo.command()
@click.option(
    "--repository",
    type=click.Choice(tuple(DOLT_REPOSITORIES), case_sensitive=False),
    required=True,
    help="Dolt repository configuration to prepare.",
)
@click.option(
    "--data-root",
    type=click.Path(file_okay=False, dir_okay=True, path_type=Path),
    default=DEFAULT_DATA_ROOT,
    show_default=True,
    help="Directory where local Dolt repositories are stored.",
)
def prepare(repository: str, data_root: Path) -> None:
    """Clone the Dolt repository if needed, otherwise pull changes."""
    repository_config = _get_repository_config(repository)
    repository_path = _prepare_repository(repository_config, data_root)
    click.echo(f"Repository is ready at {repository_path}.")
    click.echo(
        "Start Dolt SQL Server before importing: "
        f"PYTHONPATH=src python -m marketrics.cli.dolt_repo serve "
        f"--repository {repository_config.name}"
    )


@dolt_repo.command()
@click.option(
    "--repository",
    type=click.Choice(tuple(DOLT_REPOSITORIES), case_sensitive=False),
    required=True,
    help="Dolt repository configuration to serve.",
)
@click.option(
    "--data-root",
    type=click.Path(file_okay=False, dir_okay=True, path_type=Path),
    default=DEFAULT_DATA_ROOT,
    show_default=True,
    help="Directory where local Dolt repositories are stored.",
)
def serve(repository: str, data_root: Path) -> None:
    """Prepare the repository and start Dolt SQL Server."""
    from marketrics.config import settings

    repository_config = _get_repository_config(repository)
    repository_path = _prepare_repository(repository_config, data_root)

    click.echo(
        "Starting Dolt SQL Server for "
        f"'{repository_config.name}' on {settings.DOLT_HOST}:{settings.DOLT_PORT}..."
    )
    _run(
        [
            "dolt",
            "sql-server",
            "--host",
            settings.DOLT_HOST,
            "--port",
            str(settings.DOLT_PORT),
        ],
        cwd=repository_path,
    )


def _prepare_repository(
    repository_config: DoltRepositoryConfig,
    data_root: Path,
) -> Path:
    _ensure_dolt_available()

    data_root.mkdir(parents=True, exist_ok=True)
    repository_path = data_root / repository_config.database

    if not repository_path.exists():
        click.echo(
            f"Cloning '{repository_config.remote}' into {repository_path}..."
        )
        _run(
            [
                "dolt",
                "clone",
                repository_config.remote,
                repository_config.database,
            ],
            cwd=data_root,
        )
        _configure_repository_identity(repository_path)
        return repository_path

    if not (repository_path / ".dolt").is_dir():
        raise click.ClickException(
            f"{repository_path} exists, but it is not a Dolt repository."
        )

    _configure_repository_identity(repository_path)
    click.echo(f"Pulling latest changes in {repository_path}...")
    _run(["dolt", "pull"], cwd=repository_path)
    return repository_path


def _get_repository_config(repository: str) -> DoltRepositoryConfig:
    for repository_name, repository_config in DOLT_REPOSITORIES.items():
        if repository_name.lower() == repository.lower():
            return repository_config

    raise click.ClickException(f"Unknown Dolt repository: {repository}")


def _ensure_dolt_available() -> None:
    if shutil.which("dolt") is None:
        raise click.ClickException(
            "Cannot find 'dolt' command. Install Dolt and make sure it is in PATH."
        )


def _configure_repository_identity(repository_path: Path) -> None:
    user_name = os.getenv("DOLT_USER_NAME", DEFAULT_DOLT_USER_NAME)
    user_email = os.getenv("DOLT_USER_EMAIL", DEFAULT_DOLT_USER_EMAIL)

    _run(
        ["dolt", "config", "--local", "--set", "user.name", user_name],
        cwd=repository_path,
    )
    _run(
        ["dolt", "config", "--local", "--set", "user.email", user_email],
        cwd=repository_path,
    )


def _run(command: list[str], cwd: Path) -> None:
    try:
        subprocess.run(command, cwd=cwd, check=True)
    except subprocess.CalledProcessError as error:
        raise click.ClickException(
            f"Command failed with exit code {error.returncode}: {' '.join(command)}"
        ) from error


if __name__ == "__main__":
    dolt_repo()
