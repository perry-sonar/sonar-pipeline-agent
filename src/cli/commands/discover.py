"""Repository discovery command."""

import asyncio
import sys

import click

from ...models.config import AgentConfig
from ...tools.repository_discovery import discover_repositories, filter_existing_integrations
from ...utils.logging_config import setup_logging, get_logger
from ..utils.output import format_discover_output

logger = get_logger(__name__)


def resolve_organization_or_user(
    organization: str | None,
    username: str | None,
    config_obj: AgentConfig,
) -> tuple[str | None, str | None]:
    """Resolve organization or username from args or config."""
    if not organization and not username:
        if config_obj.github_organization:
            organization = config_obj.github_organization
        else:
            click.echo(
                "Error: Either --org or --user must be provided, or set GITHUB_ORGANIZATION in .env",
                err=True,
            )
            sys.exit(1)
    return organization, username


@click.command()
@click.option(
    "--org",
    "organization",
    help="GitHub organization name",
)
@click.option(
    "--user",
    "username",
    help="GitHub username",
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
def discover(
    organization: str | None,
    username: str | None,
    filter_existing: bool,
    output_format: str,
    verbose: bool,
    log_level: str | None,
) -> None:
    """Discover repositories from GitHub organization or user."""
    setup_logging(verbose=verbose, log_level=log_level)
    logger.info("Starting repository discovery")
    
    try:
        config_obj = AgentConfig.from_env()
        organization, username = resolve_organization_or_user(organization, username, config_obj)
        
        org_name = organization or username or "unknown"
        logger.info(f"Discovering repositories for: {org_name}")
        logger.debug(f"Configuration: filter_existing={filter_existing}, output_format={output_format}")

        repos = asyncio.run(
            discover_repositories(
                config_obj,
                organization=organization,
                username=username,
            )
        )
        logger.info(f"Found {len(repos)} repositories")

        if filter_existing:
            logger.info("Filtering out repositories with existing SonarQube integration")
            repos = asyncio.run(filter_existing_integrations(config_obj, repos))
            logger.info(f"After filtering: {len(repos)} repositories remaining")

        format_discover_output(repos, output_format, org_name)
        logger.info(f"Discovery completed successfully for {org_name}")

    except Exception as e:
        logger.exception(f"Error discovering repositories: {e}")
        click.echo(f"Error discovering repositories: {e}", err=True)
        sys.exit(1)



