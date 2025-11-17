"""Markdown templates for output formatting."""


def format_summary_table(summary: Any) -> str:
    """Format executive summary table."""
    return f"""## Execution Summary

| Metric | Value |
|--------|-------|
| Total Repositories | {summary.total_repositories} |
| Successful | {summary.successful} |
| Failed | {summary.failed} |
| Skipped | {summary.skipped} |
| Duration | {summary.duration_seconds:.2f} seconds |
| Start Time | {summary.start_time.isoformat() if summary.start_time else 'N/A'} |
| End Time | {summary.end_time.isoformat() if summary.end_time else 'N/A'} |

"""


def format_preflight_section(preflight_results: list[Any]) -> str:
    """Format preflight check results section."""
    if not preflight_results:
        return ""

    lines = ["## Preflight Checks\n"]
    for result in preflight_results:
        status = "✅" if result.success else "❌"
        lines.append(f"- {status} **{result.check_name}**: {result.message}")
        if result.error:
            lines.append(f"  - Error: {result.error}")
    lines.append("")
    return "\n".join(lines)


def format_repository_details(results: list[Any]) -> str:
    """Format per-repository details section."""
    if not results:
        return ""

    lines = ["## Repository Results\n"]
    for result in results:
        status = "✅" if result.success else "❌"
        lines.append(f"### {status} {result.repository}")
        if result.pr_url:
            lines.append(f"- **PR URL**: {result.pr_url}")
        if result.errors:
            lines.append("- **Errors**:")
            for error in result.errors:
                lines.append(f"  - {error}")
    lines.append("")
    return "\n".join(lines)


def format_statistics_section(statistics: Any) -> str:
    """Format statistics section."""
    lines = ["## Statistics\n"]

    if statistics.scanner_distribution:
        lines.append("### Scanner Distribution")
        for scanner, count in statistics.scanner_distribution.items():
            lines.append(f"- {scanner}: {count}")
        lines.append("")

    if statistics.failure_type_distribution:
        lines.append("### Failure Type Distribution")
        for failure_type, count in statistics.failure_type_distribution.items():
            lines.append(f"- {failure_type}: {count}")
        lines.append("")

    if statistics.average_remediation_iterations > 0:
        lines.append(f"### Average Remediation Iterations: {statistics.average_remediation_iterations:.2f}")

    lines.append("")
    return "\n".join(lines)


def format_error_summary(results: list[Any]) -> str:
    """Format error summary section."""
    failed = [r for r in results if not r.success]
    if not failed:
        return ""

    lines = ["## Error Summary\n"]
    for result in failed:
        lines.append(f"### {result.repository}")
        for error in result.errors:
            lines.append(f"- {error}")
    lines.append("")
    return "\n".join(lines)

