"""Repository analysis command."""

import asyncio
import sys

import click

from ...models.config import AgentConfig
from ...models.repository import RepositoryInfo
from ...tools.repository_discovery import discover_repositories, filter_existing_integrations
from ...utils.logging_config import setup_logging, get_logger
from ..utils.analysis import analyze_multiple_repositories, analyze_single_repository
from ..utils.output import format_analyze_multiple_output, format_analyze_single_output

logger = get_logger(__name__)


def resolve_organization_name(
    organization: str | None,
    config_obj: AgentConfig,
    target: str | None,
) -> str | None:
    """Resolve organization name from args or config."""
    if organization:
        return organization
    elif config_obj.github_organization and not target:
        return config_obj.github_organization
    return None


def create_repo_info_from_target(target: str) -> RepositoryInfo:
    """Create RepositoryInfo from target string."""
    full_name = target if "/" in target else f"{target}/{target}"
    return RepositoryInfo(
        name=full_name.split("/")[-1],
        full_name=full_name,
        url=f"https://github.com/{full_name}.git",
        default_branch="main",
        ci_provider="github",
    )


async def analyze_organization(
    org_name: str,
    config_obj: AgentConfig,
    filter_existing: bool,
    output_format: str,
) -> None:
    """Analyze all repositories in an organization."""
    logger.info(f"Starting analysis for organization: {org_name}")
    click.echo(f"Discovering repositories in organization: {org_name}")
    
    repos = asyncio.run(
        discover_repositories(
            config_obj,
            organization=org_name,
        )
    )
    logger.info(f"Found {len(repos)} repositories in organization")

    if filter_existing:
        logger.info("Filtering out repositories with existing SonarQube integration")
        repos = asyncio.run(filter_existing_integrations(config_obj, repos))
        logger.info(f"After filtering: {len(repos)} repositories to analyze")

    click.echo(f"Analyzing {len(repos)} repositories...")
    logger.info(f"Starting analysis of {len(repos)} repositories")
    contexts = await analyze_multiple_repositories(repos, config_obj, output_format)
    logger.info(f"Analysis completed for {len(contexts)} repositories")
    format_analyze_multiple_output(contexts, output_format, org_name)


async def analyze_target_repository(
    target: str,
    config_obj: AgentConfig,
    output_format: str,
) -> None:
    """Analyze a single target repository."""
    logger.info(f"Starting analysis for repository: {target}")
    repo_info = create_repo_info_from_target(target)
    logger.debug(f"Repository info: {repo_info.full_name}, branch: {repo_info.default_branch}")
    
    context = await analyze_single_repository(repo_info, config_obj, output_format)

    if context is None:
        logger.error(f"Failed to analyze repository: {target}")
        sys.exit(1)

    logger.info(f"Analysis completed for {context.full_name}")
    logger.debug(f"Languages: {context.languages}, Build systems: {context.build_systems}")
    format_analyze_single_output(context, output_format)


@click.command()
@click.argument("target", required=False)
@click.option(
    "--org",
    "organization",
    help="GitHub organization to analyze all repositories",
)
@click.option(
    "--filter-existing",
    "filter_existing",
    is_flag=True,
    default=False,
    help="Filter out repositories with existing SonarQube integration",
)
@click.option(
    "--format",
    "output_format",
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
def analyze(
    target: str | None,
    organization: str | None,
    filter_existing: bool,
    output_format: str,
    verbose: bool,
    log_level: str | None,
) -> None:
    """Analyze a single repository or all repositories in an organization."""
    setup_logging(verbose=verbose, log_level=log_level)
    logger.info("Starting repository analysis")
    
    try:
        config_obj = AgentConfig.from_env()
        org_name = resolve_organization_name(organization, config_obj, target)
        logger.debug(f"Configuration: filter_existing={filter_existing}, output_format={output_format}")

        if org_name:
            asyncio.run(analyze_organization(org_name, config_obj, filter_existing, output_format))
        elif target:
            asyncio.run(analyze_target_repository(target, config_obj, output_format))
        else:
            logger.error("Must provide either a repository name or --org option")
            click.echo("Error: Must provide either a repository name or --org option", err=True)
            sys.exit(1)

    except Exception as e:
        logger.exception(f"Error analyzing: {e}")
        click.echo(f"Error analyzing: {e}", err=True)
        sys.exit(1)



