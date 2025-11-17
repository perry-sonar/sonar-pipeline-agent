"""Integration command."""

import click


@click.command()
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


