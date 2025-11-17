"""Template reuse tools for workflow generation."""

from typing import Optional, Any

from ..models.repository import RepositoryContext
from ..models.strategy import SonarQubeStrategy
from ..learning import find_matching_template, reuse_template


def get_template_for_context(
    context: RepositoryContext,
    strategy: SonarQubeStrategy,
    backend: Optional[dict[str, Any]] = None,
    use_templates: bool = True,
) -> Optional[str]:
    """Get template workflow content for context if available."""
    if not use_templates:
        return None

    template = find_matching_template(context, strategy.scanner_type, backend)

    if template:
        return reuse_template(template, context, strategy)

    return None

