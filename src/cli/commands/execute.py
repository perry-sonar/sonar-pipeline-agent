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
from pydantic_graph import End
from ...tools.repository_cloning import cleanup_repository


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
def execute(
    repository: str,
    dry_run: bool,
    branch_name: str | None,
    update_existing: bool,
    output_format: str,
) -> None:
    """Execute SonarQube integration for a repository."""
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

    try:
        repo_info = RepositoryInfo(
            name=repository.split("/")[-1],
            full_name=repository,
            url=f"https://github.com/{repository}.git",
            default_branch="main",
            ci_provider="github",
        )

        clone_path = temp_dir / repo_info.name

        repository_context = await analyze_repository(
            repo_info,
            clone_path,
            temp_dir,
            config,
        )

        strategy = await create_strategy(repository_context, config)

        if dry_run:
            from ...tools.dry_run import preview_execution

            preview = preview_execution(strategy, repository_context)
            _output_preview(preview, output_format)
            return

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
            _output_result(result.output, output_format)
        else:
            click.echo("Execution failed: Unexpected result type", err=True)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        if output_format == "json":
            click.echo(json.dumps({"success": False, "error": str(e)}))
    finally:
        if temp_dir.exists():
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

