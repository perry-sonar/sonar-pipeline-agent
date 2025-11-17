"""Template reuse and adaptation."""

from ..models.learning import WorkflowTemplate
from ..models.repository import RepositoryContext
from ..models.strategy import SonarQubeStrategy


def reuse_template(
    template: WorkflowTemplate,
    context: RepositoryContext,
    strategy: SonarQubeStrategy,
) -> str:
    """Adapt template to current repository context."""
    workflow_content = template.workflow_content

    workflow_content = workflow_content.replace(
        template.metadata.get("project_key", ""), strategy.project_key
    )
    workflow_content = workflow_content.replace(
        template.metadata.get("organization_key", ""), strategy.organization_key
    )

    return workflow_content

