"""Executor graph for workflow generation and PR creation."""

from __future__ import annotations

from dataclasses import dataclass

from pydantic_graph import BaseNode, End, Graph, GraphRunContext

from ..agents.executor import execute_strategy
from ..models.config import AgentConfig
from ..models.repository import ExecutorState, RepositoryContext
from ..models.result import ExecutionResult
from ..models.strategy import SonarQubeStrategy
from ..tools.yaml_validation import validate_workflow_yaml
from ..tools.workflow_generator import generate_workflow


@dataclass
class GenerateWorkflow(BaseNode[ExecutorState]):
    """Generate workflow node."""

    async def run(
        self, ctx: GraphRunContext[ExecutorState]
    ) -> ValidateWorkflow | End[ExecutionResult]:
        if not ctx.state.strategy or not ctx.state.repository_context:
            ctx.state.errors.append("Missing strategy or repository_context")
            return End(None)

        try:
            use_templates = (
                ctx.state.config.use_templates if ctx.state.config else True
            )
            workflow_content = generate_workflow(
                ctx.state.strategy,
                ctx.state.repository_context,
                use_templates=use_templates,
            )
            ctx.state.workflow_content = workflow_content
            return ValidateWorkflow()
        except Exception as e:
            ctx.state.errors.append(f"Workflow generation failed: {e}")
            return End(None)


@dataclass
class ValidateWorkflow(BaseNode[ExecutorState]):
    """Validate workflow node."""

    async def run(
        self, ctx: GraphRunContext[ExecutorState]
    ) -> CreateBranch | End[ExecutionResult]:
        if not ctx.state.workflow_content:
            ctx.state.errors.append("Missing workflow_content")
            return End(None)

        is_valid, error_message = validate_workflow_yaml(ctx.state.workflow_content)
        if not is_valid:
            ctx.state.errors.append(f"Invalid workflow YAML: {error_message}")
            return End(None)

        if ctx.state.dry_run:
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
        if not ctx.state.repository_context or not ctx.state.config:
            ctx.state.errors.append("Missing repository_context or config")
            return End(None)

        try:
            from ..tools.branch_management import ensure_branch_exists, generate_branch_name

            branch_name = ctx.state.branch_name or generate_branch_name(
                ctx.state.repository_context.name
            )
            ctx.state.branch_name = branch_name

            branch_created = await ensure_branch_exists(
                ctx.state.config.github_token,
                ctx.state.repository_context.full_name,
                branch_name,
            )
            if not branch_created:
                ctx.state.errors.append("Failed to create branch")
                return End(None)

            return CreateWorkflowFile()
        except Exception as e:
            ctx.state.errors.append(f"Branch creation failed: {e}")
            return End(None)


@dataclass
class CreateWorkflowFile(BaseNode[ExecutorState]):
    """Create workflow file node."""

    async def run(
        self, ctx: GraphRunContext[ExecutorState]
    ) -> CreateSecret | End[ExecutionResult]:
        if (
            not ctx.state.workflow_content
            or not ctx.state.repository_context
            or not ctx.state.config
            or not ctx.state.branch_name
        ):
            ctx.state.errors.append("Missing required state for file creation")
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
                ctx.state.errors.append("Failed to create workflow file")
                return End(None)

            return CreateSecret()
        except Exception as e:
            ctx.state.errors.append(f"File creation failed: {e}")
            return End(None)


@dataclass
class CreateSecret(BaseNode[ExecutorState]):
    """Create secret node."""

    async def run(
        self, ctx: GraphRunContext[ExecutorState]
    ) -> CreatePullRequest | End[ExecutionResult]:
        if not ctx.state.repository_context or not ctx.state.config:
            ctx.state.errors.append("Missing repository_context or config")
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
                ctx.state.errors.append("Failed to create SONAR_TOKEN secret")

            return CreatePullRequest()
        except Exception as e:
            ctx.state.errors.append(f"Secret creation failed: {e}")
            return CreatePullRequest()


@dataclass
class CreatePullRequest(BaseNode[ExecutorState]):
    """Create pull request node."""

    async def run(self, ctx: GraphRunContext[ExecutorState]) -> End[ExecutionResult]:
        if (
            not ctx.state.repository_context
            or not ctx.state.config
            or not ctx.state.branch_name
            or not ctx.state.strategy
        ):
            ctx.state.errors.append("Missing required state for PR creation")
            return End(None)

        try:
            from ..tools.pr_management import (
                create_or_update_pr,
                generate_pr_description,
                generate_pr_title,
            )

            pr_title = generate_pr_title(ctx.state.repository_context, ctx.state.strategy)
            pr_description = generate_pr_description(
                ctx.state.repository_context, ctx.state.strategy
            )

            pr_url = await create_or_update_pr(
                ctx.state.config.github_token,
                ctx.state.repository_context.full_name,
                ctx.state.branch_name,
                pr_title,
                pr_description,
                ctx.state.update_existing,
            )
            if not pr_url:
                ctx.state.errors.append("Failed to create pull request")

            result = ExecutionResult(
                success=len(ctx.state.errors) == 0,
                pr_url=pr_url,
                branch_name=ctx.state.branch_name,
                workflow_path=".github/workflows/sonarcloud.yml",
                errors=ctx.state.errors,
            )

            if ctx.state.config and ctx.state.config.enable_learning and result.success:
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

            return End(result)
        except Exception as e:
            ctx.state.errors.append(f"PR creation failed: {e}")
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

