"""Insights CLI command."""

import click
from datetime import datetime

from ...learning import InsightStorage


@click.group()
def insights() -> None:
    """View integration insights."""
    pass


@insights.command("show")
@click.option("--repository-type", help="Filter by repository type")
@click.option("--limit", default=20, help="Limit number of insights")
def show_insights(repository_type: str | None, limit: int) -> None:
    """Show integration insights."""
    storage = InsightStorage()
    all_insights = storage.get_insights(repository_type)

    if not all_insights:
        click.echo("No insights found.")
        return

    all_insights.sort(key=lambda x: x.timestamp, reverse=True)
    insights_to_show = all_insights[:limit]

    click.echo(f"\nShowing {len(insights_to_show)} of {len(all_insights)} insight(s):\n")
    for insight in insights_to_show:
        status = "✓ Success" if insight.success else "✗ Failure"
        click.echo(f"{status} - {insight.repository_type} ({insight.scanner_type})")
        click.echo(f"  Timestamp: {insight.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        if insight.key_findings:
            click.echo(f"  Findings: {', '.join(insight.key_findings[:3])}")
        if insight.recommendations:
            click.echo(f"  Recommendations: {', '.join(insight.recommendations[:2])}")
        click.echo()


@insights.command("patterns")
def show_patterns() -> None:
    """Show common patterns."""
    storage = InsightStorage()
    patterns = storage.get_common_patterns()

    if not patterns:
        click.echo("No patterns found.")
        return

    patterns.sort(key=lambda x: x.frequency, reverse=True)
    click.echo(f"\nFound {len(patterns)} pattern(s):\n")
    for pattern in patterns[:20]:
        click.echo(f"Pattern: {pattern.description}")
        click.echo(f"  Frequency: {pattern.frequency}")
        click.echo(f"  Success Rate: {pattern.success_rate:.1%}")
        if pattern.examples:
            click.echo(f"  Examples: {', '.join(pattern.examples[:5])}")
        click.echo()

