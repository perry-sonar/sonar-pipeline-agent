"""Template capture from successful integrations."""

from datetime import datetime

from ..models.learning import WorkflowTemplate
from ..models.repository import RepositoryContext
from ..models.result import ExecutionResult
from ..models.strategy import SonarQubeStrategy


def capture_successful_template(
    result: ExecutionResult,
    context: RepositoryContext,
    strategy: SonarQubeStrategy,
    workflow_content: str,
) -> WorkflowTemplate:
    """Capture workflow template from successful integration."""
    repository_type = _derive_repository_type(context)

    template = WorkflowTemplate(
        repository_type=repository_type,
        scanner_type=strategy.scanner_type,
        languages=context.languages.copy(),
        build_systems=context.build_systems.copy(),
        project_structure=context.project_structure,
        workflow_content=workflow_content,
        success_count=1,
        failure_count=0,
        created_at=datetime.now(),
        last_used=datetime.now(),
        metadata={
            "repository_name": context.name,
            "repository_full_name": context.full_name,
            "project_key": strategy.project_key,
            "organization_key": strategy.organization_key,
        },
    )

    return template


def _derive_repository_type(context: RepositoryContext) -> str:
    """Derive repository type identifier."""
    parts = []
    if context.languages:
        parts.append("-".join(sorted(context.languages[:2])))
    if context.build_systems:
        parts.append("-".join(sorted(context.build_systems[:2])))
    parts.append(context.project_structure)
    return "_".join(parts) if parts else "unknown"

