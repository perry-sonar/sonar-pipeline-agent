"""Storage backend for learning system."""

import json
from pathlib import Path
from typing import Any, Optional
from datetime import datetime

from ..models.learning import WorkflowTemplate, IntegrationInsight, SuccessStatistics
from .storage_paths import (
    get_template_file,
    get_insight_file,
    get_statistics_path,
    get_templates_path,
    get_insights_path,
)


class StorageBackend:
    """Abstract storage interface."""

    def save_template(self, template: WorkflowTemplate) -> None:
        """Save template."""
        raise NotImplementedError

    def get_template(self, template_id: str) -> Optional[WorkflowTemplate]:
        """Get template by ID."""
        raise NotImplementedError

    def list_templates(self) -> list[WorkflowTemplate]:
        """List all templates."""
        raise NotImplementedError

    def save_insight(self, insight: IntegrationInsight) -> None:
        """Save insight."""
        raise NotImplementedError

    def get_insight(self, insight_id: str) -> Optional[IntegrationInsight]:
        """Get insight by ID."""
        raise NotImplementedError

    def list_insights(self) -> list[IntegrationInsight]:
        """List all insights."""
        raise NotImplementedError

    def save_statistics(self, statistics: SuccessStatistics) -> None:
        """Save statistics."""
        raise NotImplementedError

    def get_statistics(
        self, repository_type: str, scanner_type: str
    ) -> Optional[SuccessStatistics]:
        """Get statistics for repository type and scanner type."""
        raise NotImplementedError

    def list_all_statistics(self) -> list[SuccessStatistics]:
        """List all statistics."""
        raise NotImplementedError


class FileStorageBackend(StorageBackend):
    """File-based storage implementation."""

    def _serialize_datetime(self, obj: Any) -> Any:
        """Serialize datetime objects."""
        if isinstance(obj, datetime):
            return obj.isoformat()
        return obj

    def _deserialize_datetime(self, data: dict[str, Any]) -> dict[str, Any]:
        """Deserialize datetime objects."""
        for key in ["created_at", "last_used", "timestamp"]:
            if key in data and data[key]:
                data[key] = datetime.fromisoformat(data[key])
        return data

    def save_template(self, template: WorkflowTemplate) -> None:
        """Save template to file."""
        file_path = get_template_file(template.id)
        data = template.model_dump(mode="json")
        data = {k: self._serialize_datetime(v) for k, v in data.items()}
        file_path.write_text(json.dumps(data, indent=2))

    def get_template(self, template_id: str) -> Optional[WorkflowTemplate]:
        """Get template from file."""
        file_path = get_template_file(template_id)
        if not file_path.exists():
            return None
        try:
            data = json.loads(file_path.read_text())
            data = self._deserialize_datetime(data)
            return WorkflowTemplate(**data)
        except Exception:
            return None

    def list_templates(self) -> list[WorkflowTemplate]:
        """List all templates."""
        templates = []
        templates_dir = get_templates_path()
        for file_path in templates_dir.glob("*.json"):
            template_id = file_path.stem
            template = self.get_template(template_id)
            if template:
                templates.append(template)
        return templates

    def save_insight(self, insight: IntegrationInsight) -> None:
        """Save insight to file."""
        file_path = get_insight_file(insight.id)
        data = insight.model_dump(mode="json")
        data = {k: self._serialize_datetime(v) for k, v in data.items()}
        file_path.write_text(json.dumps(data, indent=2))

    def get_insight(self, insight_id: str) -> Optional[IntegrationInsight]:
        """Get insight from file."""
        file_path = get_insight_file(insight_id)
        if not file_path.exists():
            return None
        try:
            data = json.loads(file_path.read_text())
            data = self._deserialize_datetime(data)
            return IntegrationInsight(**data)
        except Exception:
            return None

    def list_insights(self) -> list[IntegrationInsight]:
        """List all insights."""
        insights = []
        insights_dir = get_insights_path()
        for file_path in insights_dir.glob("*.json"):
            insight_id = file_path.stem
            insight = self.get_insight(insight_id)
            if insight:
                insights.append(insight)
        return insights

    def save_statistics(self, statistics: SuccessStatistics) -> None:
        """Save statistics to file."""
        stats_path = get_statistics_path()
        all_stats = self.list_all_statistics()

        existing_index = None
        for i, stat in enumerate(all_stats):
            if (
                stat.repository_type == statistics.repository_type
                and stat.scanner_type == statistics.scanner_type
            ):
                existing_index = i
                break

        if existing_index is not None:
            all_stats[existing_index] = statistics
        else:
            all_stats.append(statistics)

        data = [s.model_dump(mode="json") for s in all_stats]
        data = [{k: self._serialize_datetime(v) for k, v in d.items()} for d in data]
        stats_path.write_text(json.dumps(data, indent=2))

    def get_statistics(
        self, repository_type: str, scanner_type: str
    ) -> Optional[SuccessStatistics]:
        """Get statistics for repository type and scanner type."""
        all_stats = self.list_all_statistics()
        for stat in all_stats:
            if stat.repository_type == repository_type and stat.scanner_type == scanner_type:
                return stat
        return None

    def list_all_statistics(self) -> list[SuccessStatistics]:
        """List all statistics."""
        stats_path = get_statistics_path()
        if not stats_path.exists():
            return []
        try:
            data = json.loads(stats_path.read_text())
            return [SuccessStatistics(**self._deserialize_datetime(d)) for d in data]
        except Exception:
            return []

