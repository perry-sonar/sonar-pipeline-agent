"""Execute command for implementing SonarQube integration."""

import asyncio
import json
from pathlib import Path

import click

from ...agents.scanner import analyze_repository
from ...agents.strategist import create_strategy
from ...graphs.executor_graph import ExecutorState, GenerateWorkflow, create_executor_graph
from ...models.config import AgentConfig
from ...models.repository import RepositoryInfo
from ...models.result import ExecutionResult
from ...utils.logging_config import setup_logging, get_logger
from pydantic_graph import End
from ...tools.repository_cloning import cleanup_repository

logger = get_logger(__name__)


@click.command()
@click.argument("repository", required=True)
@click.option(
    "--dry-run",
    is_flag=True,
    default=False,
    help="Preview execution without creating files or PRs",
)
@click.option(
    "--branch-name",
    type=str,
    default=None,
    help="Specify branch name (default: auto-generated)",
)
@click.option(
    "--update-existing",
    is_flag=True,
    default=False,
    help="Update existing PR if found",
)
@click.option(
    "--output-format",
    type=click.Choice(["json", "text"], case_sensitive=False),
    default="text",
    help="Output format",
)
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    default=False,
    help="Enable verbose logging",
)
@click.option(
    "--log-level",
    type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR"], case_sensitive=False),
    default=None,
    help="Set logging level explicitly",
)
def execute(
    repository: str,
    dry_run: bool,
    branch_name: str | None,
    update_existing: bool,
    output_format: str,
    verbose: bool,
    log_level: str | None,
) -> None:
    """Execute SonarQube integration for a repository."""
    setup_logging(verbose=verbose, log_level=log_level)
    logger.info(f"Starting execution for repository: {repository}")
    logger.debug(f"Configuration: dry_run={dry_run}, branch_name={branch_name}, "
                f"update_existing={update_existing}, output_format={output_format}")
    
    config_obj = AgentConfig.from_env()
    asyncio.run(
        _execute_integration(
            repository,
            config_obj,
            dry_run,
            branch_name,
            update_existing,
            output_format,
        )
    )


async def _execute_integration(
    repository: str,
    config: AgentConfig,
    dry_run: bool,
    branch_name: str | None,
    update_existing: bool,
    output_format: str,
) -> None:
    """Execute integration workflow."""
    import tempfile

    temp_dir = Path(tempfile.mkdtemp())
    logger.debug(f"Created temporary directory: {temp_dir}")

    try:
        repo_info = RepositoryInfo(
            name=repository.split("/")[-1],
            full_name=repository,
            url=f"https://github.com/{repository}.git",
            default_branch="main",
            ci_provider="github",
        )
        logger.info(f"Analyzing repository: {repo_info.full_name}")

        clone_path = temp_dir / repo_info.name

        repository_context = await analyze_repository(
            repo_info,
            clone_path,
            temp_dir,
            config,
        )
        logger.info(f"Repository analysis completed: {repository_context.full_name}")
        logger.debug(f"Languages: {repository_context.languages}, "
                    f"Build systems: {repository_context.build_systems}")

        logger.info("Creating integration strategy")
        strategy = await create_strategy(repository_context, config)
        logger.info(f"Strategy created: scanner={strategy.scanner_type}, "
                    f"project_key={strategy.project_key}, confidence={strategy.confidence_score:.2f}")

        if dry_run:
            logger.info("Dry run mode - generating preview only")
            from ...tools.dry_run import preview_execution

            preview = preview_execution(strategy, repository_context)
            logger.debug(f"Preview: branch={preview.branch_name}, pr_title={preview.pr_title}")
            _output_preview(preview, output_format)
            return

        logger.info("Executing integration workflow")
        graph = create_executor_graph()
        state = ExecutorState(
            strategy=strategy,
            repository_context=repository_context,
            branch_name=branch_name,
            dry_run=dry_run,
            update_existing=update_existing,
            config=config,
        )

        result = await graph.run(node=GenerateWorkflow(), state=state)

        if isinstance(result, End) and isinstance(result.output, ExecutionResult):
            if result.output.success:
                logger.info("Execution completed successfully")
                if result.output.pr_url:
                    logger.info(f"Pull request created: {result.output.pr_url}")
            else:
                logger.error(f"Execution failed: {', '.join(result.output.errors)}")
            _output_result(result.output, output_format)
        else:
            logger.error("Execution failed: Unexpected result type")
            click.echo("Execution failed: Unexpected result type", err=True)
    except Exception as e:
        logger.exception(f"Error during execution: {e}")
        click.echo(f"Error: {e}", err=True)
        if output_format == "json":
            click.echo(json.dumps({"success": False, "error": str(e)}))
    finally:
        if temp_dir.exists():
            logger.debug(f"Cleaning up temporary directory: {temp_dir}")
            cleanup_repository(temp_dir)


def _output_preview(preview, output_format: str) -> None:
    """Output execution preview."""
    if output_format == "json":
        click.echo(json.dumps(preview.model_dump(), indent=2))
    else:
        click.echo("=== Execution Preview ===")
        click.echo(f"Branch Name: {preview.branch_name}")
        click.echo(f"PR Title: {preview.pr_title}")
        click.echo(f"\nPR Description:\n{preview.pr_description}")
        click.echo(f"\nSecrets to Create: {', '.join(preview.secrets_to_create)}")
        click.echo("\n=== Workflow Content ===")
        click.echo(preview.workflow_content)


def _output_result(result: ExecutionResult, output_format: str) -> None:
    """Output execution result."""
    if output_format == "json":
        click.echo(json.dumps(result.model_dump(), indent=2))
    else:
        if result.success:
            click.echo("✅ Execution successful!")
            if result.pr_url:
                click.echo(f"Pull Request: {result.pr_url}")
            if result.branch_name:
                click.echo(f"Branch: {result.branch_name}")
            if result.workflow_path:
                click.echo(f"Workflow: {result.workflow_path}")
        else:
            click.echo("❌ Execution failed!")
            for error in result.errors:
                click.echo(f"  - {error}")

