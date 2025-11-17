"""Knowledge base updater."""

from ..models.result import IntegrationResult, ExecutionResult
from ..models.repository import RepositoryContext
from ..models.strategy import SonarQubeStrategy
from .insight_storage import InsightStorage
from .template_storage import TemplateStorage
from .success_tracking import SuccessTracker


class KnowledgeUpdater:
    """Update knowledge base with new patterns."""

    def __init__(
        self,
        insight_storage: InsightStorage | None = None,
        template_storage: TemplateStorage | None = None,
        success_tracker: SuccessTracker | None = None,
    ):
        """Initialize knowledge updater."""
        self.insight_storage = insight_storage or InsightStorage()
        self.template_storage = template_storage or TemplateStorage()
        self.success_tracker = success_tracker or SuccessTracker()

    def update_from_result(
        self,
        result: ExecutionResult | IntegrationResult,
        context: RepositoryContext,
        strategy: SonarQubeStrategy | None = None,
        workflow_content: str | None = None,
        iterations: int = 0,
    ) -> None:
        """Update knowledge base from integration result."""
        repository_type = _derive_repository_type(context)
        scanner_type = strategy.scanner_type if strategy else "unknown"

        if isinstance(result, ExecutionResult) and result.success:
            if workflow_content and strategy:
                template = _create_template_from_result(
                    result, context, strategy, workflow_content
                )
                self.template_storage.save_template(template)

            self.success_tracker.record_success(repository_type, scanner_type, iterations)
        else:
            errors = result.errors if hasattr(result, "errors") else []
            self.success_tracker.record_failure(
                repository_type, scanner_type, "; ".join(errors), iterations
            )

        insight = _create_insight_from_result(result, context, strategy)
        self.insight_storage.save_insight(insight)

    def extract_patterns(
        self, result: IntegrationResult | ExecutionResult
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

