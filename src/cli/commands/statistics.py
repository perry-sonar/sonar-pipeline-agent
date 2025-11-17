"""Statistics CLI command."""

import click

from ...learning import SuccessTracker


@click.command("statistics")
def statistics() -> None:
    """Show success statistics."""
    tracker = SuccessTracker()
    all_stats = tracker.get_all_statistics()

    if not all_stats:
        click.echo("No statistics available.")
        return

    click.echo("\nSuccess Statistics:\n")
    click.echo(f"{'Repository Type':<30} {'Scanner Type':<25} {'Success Rate':<15} {'Total':<10} {'Avg Iterations':<15}")
    click.echo("=" * 95)

    for stat in sorted(all_stats, key=lambda x: x.success_rate, reverse=True):
        click.echo(
            f"{stat.repository_type:<30} {stat.scanner_type:<25} "
            f"{stat.success_rate:.1%}          {stat.total_attempts:<10} {stat.average_iterations:.2f}"
        )

    click.echo()

