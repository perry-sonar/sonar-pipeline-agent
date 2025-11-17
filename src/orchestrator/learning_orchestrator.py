"""Learning orchestrator for integration workflow."""

from ..models.learning import WorkflowTemplate
from ..models.repository import RepositoryContext
from ..models.result import ExecutionResult, IntegrationResult
from ..models.strategy import SonarQubeStrategy
from ..learning import (
    TemplateStorage,
    KnowledgeUpdater,
    capture_successful_template,
)


class LearningOrchestrator:
    """Integrates learning into workflow."""

    def __init__(
        self,
        template_storage: TemplateStorage | None = None,
        knowledge_updater: KnowledgeUpdater | None = None,
    ):
        """Initialize learning orchestrator."""
        self.template_storage = template_storage or TemplateStorage()
        self.knowledge_updater = knowledge_updater or KnowledgeUpdater()

    def capture_successful_integration(
        self,
        result: ExecutionResult,
        context: RepositoryContext,
        strategy: SonarQubeStrategy,
        workflow_content: str,
    ) -> None:
        """Capture successful integration as template."""
        if not result.success or not workflow_content:
            return

        template = capture_successful_template(result, context, strategy, workflow_content)
        self.template_storage.save_template(template)

    def suggest_template(
        self, context: RepositoryContext, scanner_type: str
    ) -> WorkflowTemplate | None:
        """Suggest template for repository context."""
        from ..learning import find_matching_template

        return find_matching_template(context, scanner_type, self.template_storage)

    def update_knowledge_base(
        self,
        result: ExecutionResult | IntegrationResult,
        context: RepositoryContext,
        strategy: SonarQubeStrategy | None = None,
        workflow_content: str | None = None,
        iterations: int = 0,
    ) -> None:
        """Update knowledge base from integration result."""
        self.knowledge_updater.update_from_result(
            result, context, strategy, workflow_content, iterations
        )

