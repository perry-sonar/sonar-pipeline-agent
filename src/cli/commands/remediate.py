"""Remediate command for pipeline failure remediation."""

import asyncio
import json
from urllib.parse import urlparse

import click

from ...graphs.remediation_graph import MonitorPipeline, create_remediation_graph
from ...models.config import AgentConfig
from ...models.repository import RemediationState
from ...models.result import RemediationResult
from pydantic_graph import End
from ...clients.github import get_existing_pr


@click.command()
@click.argument("pr_url", required=True)
@click.option(
    "--max-iterations",
    type=int,
    default=5,
    help="Maximum number of remediation iterations (default: 5)",
)
@click.option(
    "--wait-timeout",
    type=int,
    default=600,
    help="Wait timeout for pipeline completion in seconds (default: 600)",
)
@click.option(
    "--output-format",
    type=click.Choice(["json", "text"], case_sensitive=False),
    default="text",
    help="Output format",
)
def remediate(
    pr_url: str,
    max_iterations: int,
    wait_timeout: int,
    output_format: str,
) -> None:
    """Remediate SonarQube pipeline failures for a PR."""
    config_obj = AgentConfig.from_env()
    asyncio.run(
        _remediate_pipeline(
            pr_url,
            config_obj,
            max_iterations,
            wait_timeout,
            output_format,
        )
    )


async def _remediate_pipeline(
    pr_url: str,
    config: AgentConfig,
    max_iterations: int,
    wait_timeout: int,
    output_format: str,
) -> None:
    """Remediate pipeline workflow."""
    try:
        repo, branch = await _extract_repo_and_branch(pr_url, config)
        if not repo or not branch:
            click.echo("Error: Could not extract repository and branch from PR URL", err=True)
            return

        pr_data = await get_existing_pr(config.github_token, repo, branch, "main")
        if not pr_data:
            click.echo("Error: Could not find PR", err=True)
            return

        from ...agents.scanner import analyze_repository
        from ...agents.strategist import create_strategy
        from ...models.repository import RepositoryInfo
        import tempfile
        from pathlib import Path

        temp_dir = Path(tempfile.mkdtemp())

        try:
            repo_info = RepositoryInfo(
                name=repo.split("/")[-1],
                full_name=repo,
                url=f"https://github.com/{repo}.git",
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

            graph = create_remediation_graph()
            state = RemediationState(
                pr_url=pr_url,
                branch_name=branch,
                max_iterations=max_iterations,
                repository_context=repository_context,
                strategy=strategy,
                config=config,
            )

            result = await graph.run(node=MonitorPipeline(), state=state)

            if isinstance(result, End) and isinstance(result.output, RemediationResult):
                _output_result(result.output, output_format)
            else:
                click.echo("Remediation failed: Unexpected result type", err=True)
        finally:
            from ...tools.repository_cloning import cleanup_repository

            if temp_dir.exists():
                cleanup_repository(temp_dir)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        if output_format == "json":
            click.echo(json.dumps({"success": False, "error": str(e)}))


async def _extract_repo_and_branch(pr_url: str, config: AgentConfig) -> tuple[str | None, str | None]:
    """Extract repository and branch from PR URL."""
    try:
        parsed = urlparse(pr_url)
        path_parts = parsed.path.strip("/").split("/")
        if len(path_parts) >= 4 and path_parts[2] == "pull":
            repo = f"{path_parts[0]}/{path_parts[1]}"
            pr_number = path_parts[3]

            from ...clients.github import get_repository

            pr_data = await get_existing_pr(config.github_token, repo, "", "")
            if pr_data:
                head_ref = pr_data.get("head", {}).get("ref")
                return repo, head_ref

            return repo, None
    except Exception:
        pass
    return None, None


def _output_result(result: RemediationResult, output_format: str) -> None:
    """Output remediation result."""
    if output_format == "json":
        click.echo(json.dumps(result.model_dump(), indent=2))
    else:
        if result.success:
            click.echo("✅ Remediation successful!")
            click.echo(f"Iterations: {result.iterations}")
            click.echo(f"Final Status: {result.final_status}")
        else:
            click.echo("❌ Remediation failed!")
            click.echo(f"Iterations: {result.iterations}")
            click.echo(f"Final Status: {result.final_status}")
            if result.failure_history:
                click.echo("\nFailure History:")
                for i, failure in enumerate(result.failure_history, 1):
                    click.echo(f"  {i}. {failure.failure_type.value}: {failure.error_message}")
            if result.applied_fixes:
                click.echo("\nApplied Fixes:")
                for i, fix in enumerate(result.applied_fixes, 1):
                    click.echo(f"  {i}. {fix.type}: {fix.description}")

