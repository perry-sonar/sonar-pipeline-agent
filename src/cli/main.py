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
from .commands.templates import templates
from .commands.insights import insights
from .commands.statistics import statistics
from .commands.pipeline import pipeline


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
cli.add_command(templates)
cli.add_command(insights)
cli.add_command(statistics)
cli.add_command(pipeline)


if __name__ == "__main__":
    cli()
