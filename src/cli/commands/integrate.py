"""Integration command."""

import asyncio
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

import click

from ...agents.scanner import analyze_repository
from ...agents.strategist import create_strategy
from ...graphs.executor_graph import ExecutorState, GenerateWorkflow, create_executor_graph
from ...models.config import AgentConfig
from ...models.repository import RepositoryInfo
from ...models.result import IntegrationResult, ExecutionResult, PreflightResult
from ...orchestrator.parallel_orchestrator import process_repositories_parallel
from ...orchestrator.result_aggregator import create_result_aggregator, create_summary_from_results
from ...utils.statistics import calculate_statistics
from ...utils.validation import PreflightChecker
from ...cli.output import write_output
from ...tools.repository_cloning import cleanup_repository
from pydantic_graph import End


@click.command()
@click.argument("repositories", nargs=-1, required=False)
@click.option(
    "--org",
    "organization",
    help="GitHub organization to integrate all repositories",
)
@click.option(
    "--dry-run",
    is_flag=True,
    default=False,
    help="Enable dry-run mode (preview without creating PRs)",
)
@click.option(
    "--output-format",
    type=click.Choice(["json", "markdown", "text"], case_sensitive=False),
    default="text",
    help="Output format",
)
@click.option(
    "--output-file",
    type=click.Path(path_type=Path),
    default=None,
    help="Write output to file (default: stdout)",
)
@click.option(
    "--quiet",
    is_flag=True,
    default=False,
    help="Suppress progress messages",
)
@click.option(
    "--filter-existing",
    "filter_existing",
    is_flag=True,
    default=False,
    help="Filter out repositories with existing SonarQube integration",
)
def integrate(
    repositories: tuple[str, ...],
    organization: str | None,
    dry_run: bool,
    output_format: str,
    output_file: Path | None,
    quiet: bool,
    filter_existing: bool,
) -> None:
    """Run full integration workflow for one or more repositories."""
    try:
        config_obj = AgentConfig.from_env()
        asyncio.run(
            _run_integration(
                list(repositories),
                organization,
                config_obj,
                dry_run,
                output_format,
                output_file,
                quiet,
                filter_existing,
            )
        )
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


async def _run_integration(
    repositories: list[str],
    organization: str | None,
    config: AgentConfig,
    dry_run: bool,
    output_format: str,
    output_file: Path | None,
    quiet: bool,
    filter_existing: bool,
) -> None:
    """Run integration workflow."""
    import tempfile
    from ...tools.repository_discovery import discover_repositories, filter_existing_integrations

    start_time = datetime.now()
    preflight_results: list[PreflightResult] = []
    add_result, get_results = create_result_aggregator()

    if not quiet:
        click.echo("Running preflight checks...", err=True)

    checker = PreflightChecker(config)
    preflight_results = await checker.run_all_checks()

    failed_checks = [r for r in preflight_results if not r.success]
    if failed_checks:
        click.echo("Preflight checks failed:", err=True)
        for result in failed_checks:
            click.echo(f"  - {result.check_name}: {result.message}", err=True)
        sys.exit(1)

    repo_list: list[str] = []
    if organization:
        repos = await discover_repositories(config, organization=organization)
        if filter_existing:
            repos = await filter_existing_integrations(config, repos)
        repo_list = [repo.full_name for repo in repos]
    elif repositories:
        repo_list = list(repositories)
    else:
        click.echo("Error: Must provide repositories or --org option", err=True)
        sys.exit(1)

    if not repo_list:
        click.echo("No repositories to process", err=True)
        sys.exit(0)

    async def process_repository(repo_name: str) -> IntegrationResult:
        """Process a single repository."""
        temp_dir = Path(tempfile.mkdtemp())
        try:
            repo_info = RepositoryInfo(
                name=repo_name.split("/")[-1],
                full_name=repo_name,
                url=f"https://github.com/{repo_name}.git",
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
                return IntegrationResult(
                    repository=repo_name,
                    success=True,
                    errors=[],
                    pr_url=None,
                )

            graph = create_executor_graph()
            state = ExecutorState(
                strategy=strategy,
                repository_context=repository_context,
                dry_run=dry_run,
                config=config,
            )

            result = await graph.run(node=GenerateWorkflow(), state=state)

            if isinstance(result, End) and isinstance(result.output, ExecutionResult):
                exec_result = result.output
                return IntegrationResult(
                    repository=repo_name,
                    success=exec_result.success,
                    errors=exec_result.errors,
                    pr_url=exec_result.pr_url,
                )
            else:
                return IntegrationResult(
                    repository=repo_name,
                    success=False,
                    errors=["Unexpected result type"],
                    pr_url=None,
                )
        except Exception as e:
            return IntegrationResult(
                repository=repo_name,
                success=False,
                errors=[str(e)],
                pr_url=None,
            )
        finally:
            if temp_dir.exists():
                cleanup_repository(temp_dir)

    results = await process_repositories_parallel(
        repo_list,
        process_repository,
        config,
        quiet=quiet,
    )

    for result in results:
        add_result(result)

    end_time = datetime.now()
    all_results = get_results()
    summary = create_summary_from_results(all_results, start_time, end_time)
    summary.preflight_results = preflight_results

    from ...utils.statistics import calculate_statistics

    summary.statistics = calculate_statistics(all_results)

    if output_format in ["json", "markdown"]:
        write_output(summary, output_format, output_file)
    else:
        _output_text_summary(summary, quiet)


def _output_text_summary(summary: Any, quiet: bool) -> None:
    """Output text summary."""
    if not quiet:
        click.echo("\n=== Integration Summary ===")
        click.echo(f"Total Repositories: {summary.total_repositories}")
        click.echo(f"Successful: {summary.successful}")
        click.echo(f"Failed: {summary.failed}")
        click.echo(f"Duration: {summary.duration_seconds:.2f} seconds")
        click.echo("\n=== Results ===")
        for result in summary.results:
            status = "✅" if result.success else "❌"
            click.echo(f"{status} {result.repository}")
            if result.pr_url:
                click.echo(f"  PR: {result.pr_url}")
            if result.errors:
                for error in result.errors:
                    click.echo(f"  Error: {error}")


