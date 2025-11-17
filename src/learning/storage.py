"""Storage backend for learning system."""

import json
from pathlib import Path
from typing import Any, Optional, TypedDict
from datetime import datetime

from ..models.learning import WorkflowTemplate, IntegrationInsight, SuccessStatistics
from .storage_paths import (
    get_template_file,
    get_insight_file,
    get_statistics_path,
    get_templates_path,
    get_insights_path,
)


def _serialize_datetime(obj: Any) -> Any:
    """Serialize datetime objects."""
    if isinstance(obj, datetime):
        return obj.isoformat()
    return obj


def _deserialize_datetime(data: dict[str, Any]) -> dict[str, Any]:
    """Deserialize datetime objects."""
    for key in ["created_at", "last_used", "timestamp"]:
        if key in data and data[key]:
            data[key] = datetime.fromisoformat(data[key])
    return data


def create_file_storage_backend() -> dict[str, Any]:
    """Create file-based storage backend."""
    return {
        "save_template": save_template,
        "get_template": get_template,
        "list_templates": list_templates,
        "save_insight": save_insight,
        "get_insight": get_insight,
        "list_insights": list_insights,
        "save_statistics": save_statistics,
        "get_statistics": get_statistics,
        "list_all_statistics": list_all_statistics,
    }


def save_template(template: WorkflowTemplate) -> None:
    """Save template to file."""
    file_path = get_template_file(template.id)
    data = template.model_dump(mode="json")
    data = {k: _serialize_datetime(v) for k, v in data.items()}
    file_path.write_text(json.dumps(data, indent=2))


def get_template(template_id: str) -> Optional[WorkflowTemplate]:
    """Get template from file."""
    file_path = get_template_file(template_id)
    if not file_path.exists():
        return None
    try:
        data = json.loads(file_path.read_text())
        data = _deserialize_datetime(data)
        return WorkflowTemplate(**data)
    except Exception:
        return None


def list_templates() -> list[WorkflowTemplate]:
    """List all templates."""
    templates = []
    templates_dir = get_templates_path()
    for file_path in templates_dir.glob("*.json"):
        template_id = file_path.stem
        template = get_template(template_id)
        if template:
            templates.append(template)
    return templates


def save_insight(insight: IntegrationInsight) -> None:
    """Save insight to file."""
    file_path = get_insight_file(insight.id)
    data = insight.model_dump(mode="json")
    data = {k: _serialize_datetime(v) for k, v in data.items()}
    file_path.write_text(json.dumps(data, indent=2))


def get_insight(insight_id: str) -> Optional[IntegrationInsight]:
    """Get insight from file."""
    file_path = get_insight_file(insight_id)
    if not file_path.exists():
        return None
    try:
        data = json.loads(file_path.read_text())
        data = _deserialize_datetime(data)
        return IntegrationInsight(**data)
    except Exception:
        return None


def list_insights() -> list[IntegrationInsight]:
    """List all insights."""
    insights = []
    insights_dir = get_insights_path()
    for file_path in insights_dir.glob("*.json"):
        insight_id = file_path.stem
        insight = get_insight(insight_id)
        if insight:
            insights.append(insight)
    return insights


def save_statistics(statistics: SuccessStatistics) -> None:
    """Save statistics to file."""
    stats_path = get_statistics_path()
    all_stats = list_all_statistics()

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
    data = [{k: _serialize_datetime(v) for k, v in d.items()} for d in data]
    stats_path.write_text(json.dumps(data, indent=2))


def get_statistics(
    repository_type: str, scanner_type: str
) -> Optional[SuccessStatistics]:
    """Get statistics for repository type and scanner type."""
    all_stats = list_all_statistics()
    for stat in all_stats:
        if stat.repository_type == repository_type and stat.scanner_type == scanner_type:
            return stat
    return None


def list_all_statistics() -> list[SuccessStatistics]:
    """List all statistics."""
    stats_path = get_statistics_path()
    if not stats_path.exists():
        return []
    try:
        data = json.loads(stats_path.read_text())
        return [SuccessStatistics(**_deserialize_datetime(d)) for d in data]
    except Exception:
        return []

