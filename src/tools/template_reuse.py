"""Template reuse tools for workflow generation."""

from typing import Optional

from ..models.repository import RepositoryContext
from ..models.strategy import SonarQubeStrategy
from ..learning import TemplateStorage, find_matching_template, reuse_template


def get_template_for_context(
    context: RepositoryContext,
    strategy: SonarQubeStrategy,
    storage: Optional[TemplateStorage] = None,
    use_templates: bool = True,
) -> Optional[str]:
    """Get template workflow content for context if available."""
    if not use_templates:
        return None

    template_storage = storage or TemplateStorage()
    template = find_matching_template(context, strategy.scanner_type, template_storage)

    if template:
        return reuse_template(template, context, strategy)

    return None

