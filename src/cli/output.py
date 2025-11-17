"""CLI output utilities."""

import sys
from pathlib import Path
from typing import Optional

import click

from ..models.result import ExecutionSummary
from ..output.formatters import format_output


def write_output(
    summary: ExecutionSummary,
    output_format: str,
    output_file: Optional[Path] = None,
) -> None:
    """Write output to stdout or file."""
    try:
        formatted_output = format_output(summary, output_format)
        if output_file:
            output_file.parent.mkdir(parents=True, exist_ok=True)
            output_file.write_text(formatted_output)
            click.echo(f"Output written to {output_file}", err=True)
        else:
            click.echo(formatted_output)
    except Exception as e:
        click.echo(f"Error formatting output: {e}", err=True)
        sys.exit(1)

