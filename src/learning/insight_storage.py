"""Insight storage for integration learnings."""

from typing import Optional, Any

from ..models.learning import IntegrationInsight, Pattern
from .storage import create_file_storage_backend


def save_insight(
    insight: IntegrationInsight, backend: Optional[dict[str, Any]] = None
) -> None:
    """Save insight."""
    storage = backend or create_file_storage_backend()
    storage["save_insight"](insight)


def get_insights(
    repository_type: Optional[str] = None, backend: Optional[dict[str, Any]] = None
) -> list[IntegrationInsight]:
    """Get insights, optionally filtered by repository type."""
    storage = backend or create_file_storage_backend()
    all_insights = storage["list_insights"]()
    if repository_type:
        return [
            insight
            for insight in all_insights
            if insight.repository_type == repository_type
        ]
    return all_insights


def get_common_patterns(backend: Optional[dict[str, Any]] = None) -> list[Pattern]:
    """Extract common patterns from insights."""
    storage = backend or create_file_storage_backend()
    insights = storage["list_insights"]()
    pattern_map: dict[str, Pattern] = {}

    for insight in insights:
        for finding in insight.key_findings:
            pattern_key = finding.lower().strip()
            if pattern_key not in pattern_map:
                pattern_map[pattern_key] = Pattern(
                    pattern_type="finding",
                    description=finding,
                    frequency=0,
                    success_rate=0.0,
                    examples=[],
                )

            pattern = pattern_map[pattern_key]
            pattern.frequency += 1
            if insight.success:
                pattern.success_rate = (
                    pattern.success_rate * (pattern.frequency - 1) + 1.0
                ) / pattern.frequency
            else:
                pattern.success_rate = (
                    pattern.success_rate * (pattern.frequency - 1) + 0.0
                ) / pattern.frequency

            if insight.repository_type not in pattern.examples:
                pattern.examples.append(insight.repository_type)

    return list(pattern_map.values())

