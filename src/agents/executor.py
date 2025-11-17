"""Executor Agent for workflow generation and PR creation."""

from pydantic_ai import Agent

from ..models.config import AgentConfig
from ..models.repository import RepositoryContext
from ..models.result import ExecutionResult
from ..models.strategy import SonarQubeStrategy
from ..utils.logging_config import get_logger
from ..tools.branch_management import ensure_branch_exists, generate_branch_name
from ..tools.file_management import create_workflow_file
from ..tools.pr_management import create_or_update_pr, generate_pr_description, generate_pr_title
from ..tools.secret_management import ensure_secret_exists
from ..tools.workflow_generator import generate_workflow
from ..tools.yaml_validation import validate_workflow_yaml

logger = get_logger(__name__)


def create_executor_agent(config: AgentConfig) -> Agent[str, ExecutionResult]:
    """Create Executor Agent instance."""
    model_str = _format_model_string(config)
    system_prompt = """You are an Executor Agent responsible for implementing SonarQube integrations.

Your role is to:
1. Generate valid GitHub Actions workflow YAML files
2. Create branches with appropriate names
3. Create workflow files in the correct location (.github/workflows/sonarcloud.yml)
4. Ensure secrets are created (SONAR_TOKEN)
5. Create or update pull requests with professional titles and descriptions
6. Handle errors gracefully and provide clear error messages

Workflow Requirements:
- Use ubuntu-latest runner
- Use forward slashes (/) for all paths
- Create exactly ONE workflow file: .github/workflows/sonarcloud.yml
- Include proper caching, quality gates, and coverage reporting
- Validate YAML before creating files

Always validate workflow YAML before execution."""

    return Agent(
        model_str,
        output_type=ExecutionResult,
        deps_type=AgentConfig,
        system_prompt=system_prompt,
        tools=[
            generate_workflow_tool,
            validate_workflow_tool,
            create_branch_tool,
            create_workflow_file_tool,
            create_secret_tool,
            create_pr_tool,
        ],
    )


async def execute_strategy(
    strategy: SonarQubeStrategy,
    context: RepositoryContext,
    config: AgentConfig,
    dry_run: bool = False,
    branch_name: str | None = None,
    update_existing: bool = False,
) -> ExecutionResult:
    """Execute integration strategy."""
    logger.info(f"Executing strategy for repository: {context.full_name}")
    logger.debug(f"Dry run: {dry_run}, Branch name: {branch_name}, Update existing: {update_existing}")
    
    if dry_run:
        logger.info("Dry run mode - generating preview")
        from ..tools.dry_run import preview_execution

        preview = preview_execution(strategy, context)
        logger.debug(f"Preview generated: branch={preview.branch_name}")
        return ExecutionResult(
            success=True,
            branch_name=preview.branch_name,
            workflow_path=".github/workflows/sonarcloud.yml",
            errors=[],
        )

    errors: list[str] = []
    pr_url: str | None = None
    final_branch_name: str | None = None

    try:
        logger.info("Generating workflow content")
        workflow_content = generate_workflow(strategy, context)
        logger.debug(f"Workflow generated ({len(workflow_content)} characters)")

        logger.info("Validating workflow YAML")
        is_valid, validation_error = validate_workflow_yaml(workflow_content)
        if not is_valid:
            logger.error(f"Workflow validation failed: {validation_error}")
            errors.append(f"Invalid workflow YAML: {validation_error}")
            return ExecutionResult(success=False, errors=errors)

        logger.info("Workflow validation passed")
        final_branch_name = branch_name or generate_branch_name(context.name)
        logger.info(f"Using branch name: {final_branch_name}")

        logger.info(f"Creating branch: {final_branch_name}")
        branch_created = await ensure_branch_exists(
            config.github_token,
            context.full_name,
            final_branch_name,
        )
        if not branch_created:
            logger.error("Failed to create branch")
            errors.append("Failed to create branch")
            return ExecutionResult(success=False, errors=errors, branch_name=final_branch_name)
        logger.info("Branch created successfully")

        logger.info("Creating workflow file")
        file_created = await create_workflow_file(
            config.github_token,
            context.full_name,
            workflow_content,
            final_branch_name,
        )
        if not file_created:
            logger.error("Failed to create workflow file")
            errors.append("Failed to create workflow file")
            return ExecutionResult(
                success=False,
                errors=errors,
                branch_name=final_branch_name,
                workflow_path=".github/workflows/sonarcloud.yml",
            )
        logger.info("Workflow file created successfully")

        logger.info("Ensuring SONAR_TOKEN secret exists")
        secret_created = await ensure_secret_exists(
            config.github_token,
            context.full_name,
            "SONAR_TOKEN",
            config.sonar_token,
        )
        if not secret_created:
            logger.warning("Failed to create SONAR_TOKEN secret")
            errors.append("Failed to create SONAR_TOKEN secret")
        else:
            logger.info("SONAR_TOKEN secret ensured")

        logger.info("Generating PR title and description")
        pr_title = generate_pr_title(context, strategy)
        pr_description = generate_pr_description(context, strategy)
        logger.debug(f"PR title: {pr_title}")

        logger.info(f"Creating pull request (update_existing={update_existing})")
        pr_url = await create_or_update_pr(
            config.github_token,
            context.full_name,
            final_branch_name,
            pr_title,
            pr_description,
            update_existing,
        )
        if not pr_url:
            logger.error("Failed to create pull request")
            errors.append("Failed to create pull request")
        else:
            logger.info(f"Pull request created: {pr_url}")

        success = len(errors) == 0
        if success:
            logger.info("Execution completed successfully")
        else:
            logger.error(f"Execution completed with errors: {', '.join(errors)}")
        
        return ExecutionResult(
            success=success,
            pr_url=pr_url,
            branch_name=final_branch_name,
            workflow_path=".github/workflows/sonarcloud.yml",
            errors=errors,
        )
    except Exception as e:
        logger.exception(f"Execution failed with exception: {e}")
        errors.append(f"Execution failed: {e}")
        return ExecutionResult(
            success=False,
            errors=errors,
            branch_name=final_branch_name,
            workflow_path=".github/workflows/sonarcloud.yml",
        )


def _format_model_string(config: AgentConfig) -> str:
    """Format model string based on provider."""
    return config.format_model_string()


async def generate_workflow_tool(
    strategy: SonarQubeStrategy,
    context: RepositoryContext,
) -> str:
    """Tool for generating workflow."""
    return generate_workflow(strategy, context)


async def validate_workflow_tool(workflow_content: str) -> tuple[bool, str]:
    """Tool for validating workflow YAML."""
    return validate_workflow_yaml(workflow_content)


async def create_branch_tool(
    token: str,
    repo: str,
    branch_name: str,
) -> bool:
    """Tool for creating branch."""
    return await ensure_branch_exists(token, repo, branch_name)


async def create_workflow_file_tool(
    token: str,
    repo: str,
    workflow_content: str,
    branch: str,
) -> bool:
    """Tool for creating workflow file."""
    return await create_workflow_file(token, repo, workflow_content, branch)


async def create_secret_tool(
    token: str,
    repo: str,
    secret_name: str,
    secret_value: str,
) -> bool:
    """Tool for creating secret."""
    return await ensure_secret_exists(token, repo, secret_name, secret_value)


async def create_pr_tool(
    token: str,
    repo: str,
    branch: str,
    title: str,
    description: str,
    update_existing: bool = False,
) -> str | None:
    """Tool for creating PR."""
    return await create_or_update_pr(token, repo, branch, title, description, update_existing)

