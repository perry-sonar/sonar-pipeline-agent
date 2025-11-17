"""Main CLI entry point."""

import click

from .commands.analyze import analyze
from .commands.config import config
from .commands.discover import discover
from .commands.execute import execute
from .commands.integrate import integrate
from .commands.preflight import preflight
from .commands.remediate import remediate
from .commands.strategy import strategy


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
cli.add_command(strategy)
cli.add_command(execute)
cli.add_command(remediate)


if __name__ == "__main__":
    cli()
