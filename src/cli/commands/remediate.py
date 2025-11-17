"""Remediate command for pipeline failure remediation."""

import asyncio
import json
from urllib.parse import urlparse

import click

from ...graphs.remediation_graph import MonitorPipeline, create_remediation_graph
from ...models.config import AgentConfig
from ...models.repository import RemediationState
from ...models.result import RemediationResult
from ...utils.logging_config import setup_logging, get_logger
from pydantic_graph import End
from ...clients.github import get_existing_pr

logger = get_logger(__name__)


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
def remediate(
    pr_url: str,
    max_iterations: int,
    wait_timeout: int,
    output_format: str,
    verbose: bool,
    log_level: str | None,
) -> None:
    """Remediate SonarQube pipeline failures for a PR."""
    setup_logging(verbose=verbose, log_level=log_level)
    logger.info(f"Starting remediation for PR: {pr_url}")
    logger.debug(f"Configuration: max_iterations={max_iterations}, "
                f"wait_timeout={wait_timeout}, output_format={output_format}")
    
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
        logger.info(f"Extracting repository and branch from PR URL: {pr_url}")
        repo, branch = await _extract_repo_and_branch(pr_url, config)
        if not repo or not branch:
            logger.error("Could not extract repository and branch from PR URL")
            click.echo("Error: Could not extract repository and branch from PR URL", err=True)
            return

        logger.info(f"Found repository: {repo}, branch: {branch}")
        pr_data = await get_existing_pr(config.github_token, repo, branch, "main")
        if not pr_data:
            logger.error("Could not find PR")
            click.echo("Error: Could not find PR", err=True)
            return

        from ...agents.scanner import analyze_repository
        from ...agents.strategist import create_strategy
        from ...models.repository import RepositoryInfo
        import tempfile
        from pathlib import Path

        temp_dir = Path(tempfile.mkdtemp())
        logger.debug(f"Created temporary directory: {temp_dir}")

        try:
            repo_info = RepositoryInfo(
                name=repo.split("/")[-1],
                full_name=repo,
                url=f"https://github.com/{repo}.git",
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

            logger.info("Creating strategy for remediation")
            strategy = await create_strategy(repository_context, config)
            logger.info(f"Strategy created: scanner={strategy.scanner_type}")

            logger.info("Starting remediation workflow")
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
                if result.output.success:
                    logger.info(f"Remediation completed successfully after {result.output.iterations} iterations")
                else:
                    logger.error(f"Remediation failed after {result.output.iterations} iterations: "
                               f"{result.output.final_status}")
                _output_result(result.output, output_format)
            else:
                logger.error("Remediation failed: Unexpected result type")
                click.echo("Remediation failed: Unexpected result type", err=True)
        finally:
            from ...tools.repository_cloning import cleanup_repository

            if temp_dir.exists():
                logger.debug(f"Cleaning up temporary directory: {temp_dir}")
                cleanup_repository(temp_dir)
    except Exception as e:
        logger.exception(f"Error during remediation: {e}")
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

