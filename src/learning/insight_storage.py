"""Insight storage for integration learnings."""

from typing import Optional

from ..models.learning import IntegrationInsight, Pattern
from .storage import FileStorageBackend, StorageBackend


class InsightStorage:
    """Store insights from integrations."""

    def __init__(self, backend: Optional[StorageBackend] = None):
        """Initialize insight storage."""
        self.backend = backend or FileStorageBackend()

    def save_insight(self, insight: IntegrationInsight) -> None:
        """Save insight."""
        self.backend.save_insight(insight)

    def get_insights(self, repository_type: Optional[str] = None) -> list[IntegrationInsight]:
        """Get insights, optionally filtered by repository type."""
        all_insights = self.backend.list_insights()
        if repository_type:
            return [
                insight
                for insight in all_insights
                if insight.repository_type == repository_type
            ]
        return all_insights

    def get_common_patterns(self) -> list[Pattern]:
        """Extract common patterns from insights."""
        insights = self.backend.list_insights()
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

