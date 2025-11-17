"""Template storage and retrieval."""

from typing import Optional, Any

from ..models.learning import WorkflowTemplate
from ..models.repository import RepositoryContext
from .storage import create_file_storage_backend


def save_template(
    template: WorkflowTemplate, backend: Optional[dict[str, Any]] = None
) -> None:
    """Save template."""
    storage = backend or create_file_storage_backend()
    storage["save_template"](template)


def get_template(
    template_id: str, backend: Optional[dict[str, Any]] = None
) -> Optional[WorkflowTemplate]:
    """Get template by ID."""
    storage = backend or create_file_storage_backend()
    return storage["get_template"](template_id)


def list_templates(backend: Optional[dict[str, Any]] = None) -> list[WorkflowTemplate]:
    """List all templates."""
    storage = backend or create_file_storage_backend()
    return storage["list_templates"]()


def find_similar_templates(
    context: RepositoryContext,
    scanner_type: str,
    backend: Optional[dict[str, Any]] = None,
    min_similarity: float = 0.7,
) -> list[WorkflowTemplate]:
    """Find similar templates based on repository context."""
    from .similarity import calculate_similarity

    storage = backend or create_file_storage_backend()
    all_templates = storage["list_templates"]()
    matching_templates = []

    for template in all_templates:
        if template.scanner_type != scanner_type:
            continue

        template_context = RepositoryContext(
            name=template.repository_type,
            full_name=template.repository_type,
            url="",
            languages=template.languages,
            build_systems=template.build_systems,
            project_structure=template.project_structure,
            ci_provider=context.ci_provider,
        )

        similarity = calculate_similarity(context, template_context)
        if similarity >= min_similarity:
            matching_templates.append((similarity, template))

    matching_templates.sort(key=lambda x: x[0], reverse=True)
    return [template for _, template in matching_templates]


def get_template_by_type(
    repository_type: str,
    scanner_type: str,
    backend: Optional[dict[str, Any]] = None,
) -> Optional[WorkflowTemplate]:
    """Get template by repository type and scanner type."""
    storage = backend or create_file_storage_backend()
    templates = storage["list_templates"]()
    for template in templates:
        if (
            template.repository_type == repository_type
            and template.scanner_type == scanner_type
        ):
            return template
    return None

