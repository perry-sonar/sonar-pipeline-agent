"""Progress reporting utilities."""

from typing import Callable, Optional

import click

from ..models.result import ProgressUpdate


def report_progress_start(total: int, quiet: bool = False) -> None:
    """Report progress start."""
    if not quiet:
        click.echo(f"Processing {total} repositories...", err=True)


def report_progress_update(
    current: int,
    total: int,
    repository: str,
    status: str,
    message: str,
    quiet: bool = False,
    callback: Optional[Callable[[ProgressUpdate], None]] = None,
) -> None:
    """Report progress update."""
    update = ProgressUpdate(
        current=current,
        total=total,
        repository=repository,
        status=status,
        message=message,
    )
    if callback:
        callback(update)
    if not quiet:
        from .progress_messages import format_progress_message

        click.echo(format_progress_message(update), err=True)


def report_progress_complete(current: int, total: int, quiet: bool = False) -> None:
    """Report progress completion."""
    if not quiet:
        click.echo(f"Completed {current}/{total} repositories", err=True)

