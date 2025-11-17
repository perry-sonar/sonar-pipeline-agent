"""Learning system module."""

from .template_storage import TemplateStorage
from .template_capture import capture_successful_template
from .template_matcher import find_matching_template
from .template_reuse import reuse_template
from .insight_storage import InsightStorage
from .success_tracking import SuccessTracker
from .knowledge_updater import KnowledgeUpdater
from .similarity import calculate_similarity

__all__ = [
    "TemplateStorage",
    "capture_successful_template",
    "find_matching_template",
    "reuse_template",
    "InsightStorage",
    "SuccessTracker",
    "KnowledgeUpdater",
    "calculate_similarity",
]

