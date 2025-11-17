"""Preflight checks command."""

import asyncio
import sys

import click

from ...models.config import AgentConfig
from ...utils.validation import run_all_preflight_checks
from ..utils.output import format_preflight_output


@click.command()
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["json", "text"], case_sensitive=False),
    default="text",
    help="Output format",
)
def preflight(output_format: str) -> None:
    """Run preflight checks."""
    try:
        config_obj = AgentConfig.from_env()
        results = asyncio.run(run_all_preflight_checks(config_obj))
        format_preflight_output(results, output_format)
    except Exception as e:
        click.echo(f"Error running preflight checks: {e}", err=True)
        sys.exit(1)



