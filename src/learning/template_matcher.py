"""Template matching logic."""

from typing import Optional, Any

from ..models.learning import WorkflowTemplate
from ..models.repository import RepositoryContext
from .template_storage import find_similar_templates
from .similarity import calculate_similarity


def find_matching_template(
    context: RepositoryContext,
    scanner_type: str,
    backend: Optional[dict[str, Any]] = None,
    min_similarity: float = 0.7,
    min_success_rate: float = 0.8,
) -> Optional[WorkflowTemplate]:
    """Find matching template for repository context."""
    similar_templates = find_similar_templates(
        context, scanner_type, backend, min_similarity=min_similarity
    )

    if not similar_templates:
        return None

    for template in similar_templates:
        total_uses = template.success_count + template.failure_count
        if total_uses == 0:
            continue

        success_rate = template.success_count / total_uses
        if success_rate >= min_success_rate:
            return template

    return similar_templates[0] if similar_templates else None

