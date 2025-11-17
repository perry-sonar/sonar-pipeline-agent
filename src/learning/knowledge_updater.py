"""Knowledge base updater."""

from typing import Optional, Any

from ..models.result import IntegrationResult, ExecutionResult
from ..models.repository import RepositoryContext
from ..models.strategy import SonarQubeStrategy
from .insight_storage import save_insight
from .template_storage import save_template
from .success_tracking import record_success, record_failure


def update_knowledge_from_result(
    result: ExecutionResult | IntegrationResult,
    context: RepositoryContext,
    strategy: SonarQubeStrategy | None = None,
    workflow_content: str | None = None,
    iterations: int = 0,
    backend: Optional[dict[str, Any]] = None,
) -> None:
    """Update knowledge base from integration result."""
    repository_type = _derive_repository_type(context)
    scanner_type = strategy.scanner_type if strategy else "unknown"

    if isinstance(result, ExecutionResult) and result.success:
        if workflow_content and strategy:
            template = _create_template_from_result(
                result, context, strategy, workflow_content
            )
            save_template(template, backend)

        record_success(repository_type, scanner_type, backend, iterations)
    else:
        errors = result.errors if hasattr(result, "errors") else []
        record_failure(
            repository_type, scanner_type, "; ".join(errors), backend, iterations
        )

    insight = _create_insight_from_result(result, context, strategy)
    save_insight(insight, backend)


def extract_patterns(
    result: IntegrationResult | ExecutionResult
) -> list[str]:
    """Extract patterns from result."""
    patterns = []
    if result.success:
        patterns.append("Successful integration")
    else:
        errors = result.errors if hasattr(result, "errors") else []
        for error in errors:
            patterns.append(f"Failure: {error}")
    return patterns


def _derive_repository_type(context: RepositoryContext) -> str:
    """Derive repository type identifier."""
    parts = []
    if context.languages:
        parts.append("-".join(sorted(context.languages[:2])))
    if context.build_systems:
        parts.append("-".join(sorted(context.build_systems[:2])))
    parts.append(context.project_structure)
    return "_".join(parts) if parts else "unknown"


def _create_template_from_result(
    result: ExecutionResult,
    context: RepositoryContext,
    strategy: SonarQubeStrategy,
    workflow_content: str,
) -> "WorkflowTemplate":
    """Create template from successful result."""
    from .template_capture import capture_successful_template
    from ..models.learning import WorkflowTemplate

    return capture_successful_template(result, context, strategy, workflow_content)


def _create_insight_from_result(
    result: IntegrationResult | ExecutionResult,
    context: RepositoryContext,
    strategy: SonarQubeStrategy | None,
) -> "IntegrationInsight":
    """Create insight from result."""
    from datetime import datetime
    from ..models.learning import IntegrationInsight

    repository_type = _derive_repository_type(context)
    scanner_type = strategy.scanner_type if strategy else "unknown"

    key_findings = []
    if result.success:
        key_findings.append("Integration completed successfully")
    else:
        errors = result.errors if hasattr(result, "errors") else []
        key_findings.extend([f"Error: {error}" for error in errors])

    recommendations = []
    if not result.success:
        recommendations.append("Review error messages and retry")
        if strategy:
            recommendations.append(f"Verify scanner type: {strategy.scanner_type}")

    return IntegrationInsight(
        repository_type=repository_type,
        scanner_type=scanner_type,
        success=result.success,
        key_findings=key_findings,
        recommendations=recommendations,
        timestamp=datetime.now(),
        metadata={
            "repository_name": context.name,
            "repository_full_name": context.full_name,
        },
    )

