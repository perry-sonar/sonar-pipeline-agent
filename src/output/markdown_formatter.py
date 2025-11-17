"""Markdown output formatter."""

from ..models.result import ExecutionSummary
from .markdown_templates import (
    format_summary_table,
    format_preflight_section,
    format_repository_details,
    format_statistics_section,
    format_error_summary,
)


def format_markdown_summary(summary: ExecutionSummary) -> str:
    """Format execution summary as Markdown."""
    sections = [
        "# SonarQube Integration Execution Report\n",
        format_summary_table(summary),
        format_preflight_section(summary.preflight_results),
        format_repository_details(summary.results),
        format_statistics_section(summary.statistics),
        format_error_summary(summary.results),
    ]
    return "\n".join(sections)

