"""Executor graph for workflow generation and PR creation."""

from __future__ import annotations

from dataclasses import dataclass

from pydantic_graph import BaseNode, End, Graph, GraphRunContext

from ..agents.executor import execute_strategy
from ..models.config import AgentConfig
from ..models.repository import ExecutorState, RepositoryContext
from ..models.result import ExecutionResult
from ..models.strategy import SonarQubeStrategy
from ..utils.logging_config import get_logger
from ..tools.yaml_validation import validate_workflow_yaml
from ..tools.workflow_generator import generate_workflow

logger = get_logger(__name__)


@dataclass
class GenerateWorkflow(BaseNode[ExecutorState]):
    """Generate workflow node."""

    async def run(
        self, ctx: GraphRunContext[ExecutorState]
    ) -> ValidateWorkflow | End[ExecutionResult]:
        logger.info("Generating workflow")
        if not ctx.state.strategy or not ctx.state.repository_context:
            error_msg = "Missing strategy or repository_context"
            logger.error(error_msg)
            ctx.state.errors.append(error_msg)
            return End(None)

        try:
            use_templates = (
                ctx.state.config.use_templates if ctx.state.config else True
            )
            logger.debug(f"Generating workflow (use_templates={use_templates})")
            workflow_content = generate_workflow(
                ctx.state.strategy,
                ctx.state.repository_context,
                use_templates=use_templates,
            )
            ctx.state.workflow_content = workflow_content
            logger.info(f"Workflow generated ({len(workflow_content)} characters)")
            return ValidateWorkflow()
        except Exception as e:
            error_msg = f"Workflow generation failed: {e}"
            logger.exception(error_msg)
            ctx.state.errors.append(error_msg)
            return End(None)


@dataclass
class ValidateWorkflow(BaseNode[ExecutorState]):
    """Validate workflow node."""

    async def run(
        self, ctx: GraphRunContext[ExecutorState]
    ) -> CreateBranch | End[ExecutionResult]:
        logger.info("Validating workflow YAML")
        if not ctx.state.workflow_content:
            error_msg = "Missing workflow_content"
            logger.error(error_msg)
            ctx.state.errors.append(error_msg)
            return End(None)

        is_valid, error_message = validate_workflow_yaml(ctx.state.workflow_content)
        if not is_valid:
            error_msg = f"Invalid workflow YAML: {error_message}"
            logger.error(error_msg)
            ctx.state.errors.append(error_msg)
            return End(None)

        logger.info("Workflow YAML validation passed")
        if ctx.state.dry_run:
            logger.info("Dry run mode - returning preview result")
            from ..models.result import ExecutionResult

            return End(
                ExecutionResult(
                    success=True,
                    branch_name=ctx.state.branch_name,
                    workflow_path=".github/workflows/sonarcloud.yml",
                    errors=[],
                )
            )

        return CreateBranch()


@dataclass
class CreateBranch(BaseNode[ExecutorState]):
    """Create branch node."""

    async def run(
        self, ctx: GraphRunContext[ExecutorState]
    ) -> CreateWorkflowFile | End[ExecutionResult]:
        logger.info("Creating branch")
        if not ctx.state.repository_context or not ctx.state.config:
            error_msg = "Missing repository_context or config"
            logger.error(error_msg)
            ctx.state.errors.append(error_msg)
            return End(None)

        try:
            from ..tools.branch_management import ensure_branch_exists, generate_branch_name

            branch_name = ctx.state.branch_name or generate_branch_name(
                ctx.state.repository_context.name
            )
            ctx.state.branch_name = branch_name
            logger.info(f"Using branch name: {branch_name}")

            branch_created = await ensure_branch_exists(
                ctx.state.config.github_token,
                ctx.state.repository_context.full_name,
                branch_name,
            )
            if not branch_created:
                error_msg = "Failed to create branch"
                logger.error(error_msg)
                ctx.state.errors.append(error_msg)
                return End(None)

            logger.info("Branch created successfully")
            return CreateWorkflowFile()
        except Exception as e:
            error_msg = f"Branch creation failed: {e}"
            logger.exception(error_msg)
            ctx.state.errors.append(error_msg)
            return End(None)


@dataclass
class CreateWorkflowFile(BaseNode[ExecutorState]):
    """Create workflow file node."""

    async def run(
        self, ctx: GraphRunContext[ExecutorState]
    ) -> CreateSecret | End[ExecutionResult]:
        logger.info("Creating workflow file")
        if (
            not ctx.state.workflow_content
            or not ctx.state.repository_context
            or not ctx.state.config
            or not ctx.state.branch_name
        ):
            error_msg = "Missing required state for file creation"
            logger.error(error_msg)
            ctx.state.errors.append(error_msg)
            return End(None)

        try:
            from ..tools.file_management import create_workflow_file

            file_created = await create_workflow_file(
                ctx.state.config.github_token,
                ctx.state.repository_context.full_name,
                ctx.state.workflow_content,
                ctx.state.branch_name,
            )
            if not file_created:
                error_msg = "Failed to create workflow file"
                logger.error(error_msg)
                ctx.state.errors.append(error_msg)
                return End(None)

            logger.info("Workflow file created successfully")
            return CreateSecret()
        except Exception as e:
            error_msg = f"File creation failed: {e}"
            logger.exception(error_msg)
            ctx.state.errors.append(error_msg)
            return End(None)


@dataclass
class CreateSecret(BaseNode[ExecutorState]):
    """Create secret node."""

    async def run(
        self, ctx: GraphRunContext[ExecutorState]
    ) -> CreatePullRequest | End[ExecutionResult]:
        logger.info("Ensuring SONAR_TOKEN secret exists")
        if not ctx.state.repository_context or not ctx.state.config:
            error_msg = "Missing repository_context or config"
            logger.error(error_msg)
            ctx.state.errors.append(error_msg)
            return End(None)

        try:
            from ..tools.secret_management import ensure_secret_exists

            secret_created = await ensure_secret_exists(
                ctx.state.config.github_token,
                ctx.state.repository_context.full_name,
                "SONAR_TOKEN",
                ctx.state.config.sonar_token,
            )
            if not secret_created:
                error_msg = "Failed to create SONAR_TOKEN secret"
                logger.warning(error_msg)
                ctx.state.errors.append(error_msg)
            else:
                logger.info("SONAR_TOKEN secret ensured")

            return CreatePullRequest()
        except Exception as e:
            error_msg = f"Secret creation failed: {e}"
            logger.exception(error_msg)
            ctx.state.errors.append(error_msg)
            return CreatePullRequest()


@dataclass
class CreatePullRequest(BaseNode[ExecutorState]):
    """Create pull request node."""

    async def run(self, ctx: GraphRunContext[ExecutorState]) -> End[ExecutionResult]:
        logger.info("Creating pull request")
        if (
            not ctx.state.repository_context
            or not ctx.state.config
            or not ctx.state.branch_name
            or not ctx.state.strategy
        ):
            error_msg = "Missing required state for PR creation"
            logger.error(error_msg)
            ctx.state.errors.append(error_msg)
            return End(None)

        try:
            from ..tools.pr_management import (
                create_or_update_pr,
                generate_pr_description,
                generate_pr_title,
            )

            logger.debug("Generating PR title and description")
            pr_title = generate_pr_title(ctx.state.repository_context, ctx.state.strategy)
            pr_description = generate_pr_description(
                ctx.state.repository_context, ctx.state.strategy
            )
            logger.debug(f"PR title: {pr_title}")

            logger.info(f"Creating pull request (update_existing={ctx.state.update_existing})")
            pr_url = await create_or_update_pr(
                ctx.state.config.github_token,
                ctx.state.repository_context.full_name,
                ctx.state.branch_name,
                pr_title,
                pr_description,
                ctx.state.update_existing,
            )
            if not pr_url:
                error_msg = "Failed to create pull request"
                logger.error(error_msg)
                ctx.state.errors.append(error_msg)
            else:
                logger.info(f"Pull request created: {pr_url}")

            result = ExecutionResult(
                success=len(ctx.state.errors) == 0,
                pr_url=pr_url,
                branch_name=ctx.state.branch_name,
                workflow_path=".github/workflows/sonarcloud.yml",
                errors=ctx.state.errors,
            )

            if ctx.state.config and ctx.state.config.enable_learning and result.success:
                logger.info("Capturing successful integration for learning")
                from ..orchestrator.learning_orchestrator import (
                    capture_successful_integration,
                    update_knowledge_base,
                )

                capture_successful_integration(
                    result,
                    ctx.state.repository_context,
                    ctx.state.strategy,
                    ctx.state.workflow_content or "",
                )
                update_knowledge_base(
                    result,
                    ctx.state.repository_context,
                    ctx.state.strategy,
                    ctx.state.workflow_content,
                )

            if result.success:
                logger.info("Execution completed successfully")
            else:
                logger.error(f"Execution completed with errors: {', '.join(result.errors)}")
            
            return End(result)
        except Exception as e:
            error_msg = f"PR creation failed: {e}"
            logger.exception(error_msg)
            ctx.state.errors.append(error_msg)
            return End(
                ExecutionResult(
                    success=False,
                    errors=ctx.state.errors,
                    branch_name=ctx.state.branch_name,
                    workflow_path=".github/workflows/sonarcloud.yml",
                )
            )


def create_executor_graph() -> Graph[ExecutorState]:
    """Create executor graph for workflow generation and PR creation."""
    return Graph(
        nodes=(
            GenerateWorkflow,
            ValidateWorkflow,
            CreateBranch,
            CreateWorkflowFile,
            CreateSecret,
            CreatePullRequest,
        ),
        state_type=ExecutorState,
    )

