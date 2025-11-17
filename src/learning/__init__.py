"""Learning system module."""

from .template_storage import (
    save_template,
    get_template,
    list_templates,
    find_similar_templates,
    get_template_by_type,
)
from .template_capture import capture_successful_template
from .template_matcher import find_matching_template
from .template_reuse import reuse_template
from .insight_storage import save_insight, get_insights, get_common_patterns
from .success_tracking import (
    record_success,
    record_failure,
    get_success_rate,
    get_statistics,
    get_all_statistics,
)
from .knowledge_updater import update_knowledge_from_result, extract_patterns
from .similarity import calculate_similarity

__all__ = [
    "save_template",
    "get_template",
    "list_templates",
    "find_similar_templates",
    "get_template_by_type",
    "capture_successful_template",
    "find_matching_template",
    "reuse_template",
    "save_insight",
    "get_insights",
    "get_common_patterns",
    "record_success",
    "record_failure",
    "get_success_rate",
    "get_statistics",
    "get_all_statistics",
    "update_knowledge_from_result",
    "extract_patterns",
    "calculate_similarity",
]

