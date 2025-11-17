"""Output formatters factory."""

from typing import Literal

from ..models.result import ExecutionSummary
from .json_formatter import format_json_summary
from .markdown_formatter import format_markdown_summary


def format_output(
    summary: ExecutionSummary, output_format: Literal["json", "markdown"]
) -> str:
    """Format output based on format type."""
    if output_format == "json":
        return format_json_summary(summary)
    elif output_format == "markdown":
        return format_markdown_summary(summary)
    else:
        raise ValueError(f"Unknown output format: {output_format}")

