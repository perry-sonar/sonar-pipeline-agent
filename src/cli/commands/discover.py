"""Repository discovery command."""

import asyncio
import sys

import click

from ...models.config import AgentConfig
from ...tools.repository_discovery import discover_repositories, filter_existing_integrations
from ..utils.output import format_discover_output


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
def discover(
    organization: str | None,
    username: str | None,
    filter_existing: bool,
    output_format: str,
) -> None:
    """Discover repositories from GitHub organization or user."""
    try:
        config_obj = AgentConfig.from_env()
        organization, username = resolve_organization_or_user(organization, username, config_obj)

        repos = asyncio.run(
            discover_repositories(
                config_obj,
                organization=organization,
                username=username,
            )
        )

        if filter_existing:
            repos = asyncio.run(filter_existing_integrations(config_obj, repos))

        org_name = organization or username or "unknown"
        format_discover_output(repos, output_format, org_name)

    except Exception as e:
        click.echo(f"Error discovering repositories: {e}", err=True)
        sys.exit(1)



