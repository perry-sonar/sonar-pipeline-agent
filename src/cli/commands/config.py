"""Configuration command."""

import sys

import click

from ...models.config import AgentConfig
from ..utils.output import format_config_output


@click.command()
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["json", "text"], case_sensitive=False),
    default="text",
    help="Output format",
)
def config(output_format: str) -> None:
    """Show current configuration (secrets masked)."""
    try:
        config_obj = AgentConfig.from_env()
        masked = config_obj.mask_secrets()
        format_config_output(masked, output_format)
    except Exception as e:
        click.echo(f"Error loading configuration: {e}", err=True)
        sys.exit(1)



