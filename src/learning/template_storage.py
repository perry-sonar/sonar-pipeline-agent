"""Template storage and retrieval."""

from typing import Optional
from datetime import datetime

from ..models.learning import WorkflowTemplate
from ..models.repository import RepositoryContext
from .storage import FileStorageBackend, StorageBackend


class TemplateStorage:
    """Store and retrieve workflow templates."""

    def __init__(self, backend: Optional[StorageBackend] = None):
        """Initialize template storage."""
        self.backend = backend or FileStorageBackend()

    def save_template(self, template: WorkflowTemplate) -> None:
        """Save template."""
        self.backend.save_template(template)

    def get_template(self, template_id: str) -> Optional[WorkflowTemplate]:
        """Get template by ID."""
        return self.backend.get_template(template_id)

    def list_templates(self) -> list[WorkflowTemplate]:
        """List all templates."""
        return self.backend.list_templates()

    def find_similar_templates(
        self, context: RepositoryContext, scanner_type: str, min_similarity: float = 0.7
    ) -> list[WorkflowTemplate]:
        """Find similar templates based on repository context."""
        from .similarity import calculate_similarity

        all_templates = self.backend.list_templates()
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
        self, repository_type: str, scanner_type: str
    ) -> Optional[WorkflowTemplate]:
        """Get template by repository type and scanner type."""
        templates = self.backend.list_templates()
        for template in templates:
            if (
                template.repository_type == repository_type
                and template.scanner_type == scanner_type
            ):
                return template
        return None

