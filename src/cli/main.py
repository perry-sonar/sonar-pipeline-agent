import asyncio
import json
import sys
from typing import Any

import click

from ..models.config import AgentConfig
from ..utils.validation import PreflightChecker


@click.group()
@click.version_option(version="0.1.0")
def cli() -> None:
    """SonarQube Pipeline Agent - Intelligent CI/CD integration."""
    pass


@cli.command()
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

        if output_format == "json":
            click.echo(json.dumps(masked, indent=2))
        else:
            click.echo("Configuration:")
            for key, value in masked.items():
                click.echo(f"  {key}: {value}")
    except Exception as e:
        click.echo(f"Error loading configuration: {e}", err=True)
        sys.exit(1)


@cli.command()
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
        checker = PreflightChecker(config_obj)
        results = asyncio.run(checker.run_all_checks())

        if output_format == "json":
            click.echo(
                json.dumps(
                    [r.model_dump() for r in results],
                    indent=2,
                )
            )
        else:
            click.echo("Preflight Checks:")
            all_passed = True
            for result in results:
                status = "✓" if result.success else "✗"
                color = "green" if result.success else "red"
                click.echo(
                    f"  {status} {result.check_name}: {click.style(result.message, fg=color)}"
                )
                if result.error:
                    click.echo(f"    Error: {result.error}", err=True)
                if not result.success:
                    all_passed = False

            if not all_passed:
                sys.exit(1)
    except Exception as e:
        click.echo(f"Error running preflight checks: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option(
    "--dry-run",
    is_flag=True,
    default=False,
    help="Enable dry-run mode (preview without creating PRs)",
)
def integrate(dry_run: bool) -> None:
    """Run integration workflow (not yet implemented)."""
    click.echo("Integration workflow not yet implemented in Milestone 1")
    if dry_run:
        click.echo("Dry-run mode enabled")


if __name__ == "__main__":
    cli()

