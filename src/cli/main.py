"""Main CLI entry point."""

import click

from .commands.analyze import analyze
from .commands.config import config
from .commands.discover import discover
from .commands.integrate import integrate
from .commands.preflight import preflight


@click.group()
@click.version_option(version="0.1.0")
def cli() -> None:
    """SonarQube Pipeline Agent - Intelligent CI/CD integration."""
    pass


cli.add_command(config)
cli.add_command(preflight)
cli.add_command(integrate)
cli.add_command(discover)
cli.add_command(analyze)


if __name__ == "__main__":
    cli()
