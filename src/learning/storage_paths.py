"""Storage paths for learning system."""

from pathlib import Path
from typing import Optional


def get_storage_base_path() -> Path:
    """Get base storage path for learning system."""
    base = Path.home() / ".sonar-pipeline-agent" / "learning"
    base.mkdir(parents=True, exist_ok=True)
    return base


def get_templates_path() -> Path:
    """Get templates storage path."""
    path = get_storage_base_path() / "templates"
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_insights_path() -> Path:
    """Get insights storage path."""
    path = get_storage_base_path() / "insights"
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_statistics_path() -> Path:
    """Get statistics storage path."""
    return get_storage_base_path() / "statistics.json"


def get_template_file(template_id: str) -> Path:
    """Get template file path."""
    return get_templates_path() / f"{template_id}.json"


def get_insight_file(insight_id: str) -> Path:
    """Get insight file path."""
    return get_insights_path() / f"{insight_id}.json"

