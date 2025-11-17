"""Learning orchestrator for integration workflow."""

from typing import Optional, Any

from ..models.learning import WorkflowTemplate
from ..models.repository import RepositoryContext
from ..models.result import ExecutionResult, IntegrationResult
from ..models.strategy import SonarQubeStrategy
from ..learning import (
    capture_successful_template,
    find_matching_template,
    save_template,
    update_knowledge_from_result,
)


def capture_successful_integration(
    result: ExecutionResult,
    context: RepositoryContext,
    strategy: SonarQubeStrategy,
    workflow_content: str,
    backend: Optional[dict[str, Any]] = None,
) -> None:
    """Capture successful integration as template."""
    if not result.success or not workflow_content:
        return

    template = capture_successful_template(result, context, strategy, workflow_content)
    save_template(template, backend)


def suggest_template(
    context: RepositoryContext,
    scanner_type: str,
    backend: Optional[dict[str, Any]] = None,
) -> WorkflowTemplate | None:
    """Suggest template for repository context."""
    return find_matching_template(context, scanner_type, backend)


def update_knowledge_base(
    result: ExecutionResult | IntegrationResult,
    context: RepositoryContext,
    strategy: SonarQubeStrategy | None = None,
    workflow_content: str | None = None,
    iterations: int = 0,
    backend: Optional[dict[str, Any]] = None,
) -> None:
    """Update knowledge base from integration result."""
    update_knowledge_from_result(
        result, context, strategy, workflow_content, iterations, backend
    )

