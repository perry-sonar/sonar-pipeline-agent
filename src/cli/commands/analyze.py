"""Repository analysis command."""

import asyncio
import sys

import click

from ...models.config import AgentConfig
from ...models.repository import RepositoryInfo
from ...tools.repository_discovery import discover_repositories, filter_existing_integrations
from ..utils.analysis import analyze_multiple_repositories, analyze_single_repository
from ..utils.output import format_analyze_multiple_output, format_analyze_single_output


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
    click.echo(f"Discovering repositories in organization: {org_name}")
    repos = asyncio.run(
        discover_repositories(
            config_obj,
            organization=org_name,
        )
    )

    if filter_existing:
        repos = asyncio.run(filter_existing_integrations(config_obj, repos))

    click.echo(f"Analyzing {len(repos)} repositories...")
    contexts = await analyze_multiple_repositories(repos, config_obj, output_format)
    format_analyze_multiple_output(contexts, output_format, org_name)


async def analyze_target_repository(
    target: str,
    config_obj: AgentConfig,
    output_format: str,
) -> None:
    """Analyze a single target repository."""
    repo_info = create_repo_info_from_target(target)
    context = await analyze_single_repository(repo_info, config_obj, output_format)

    if context is None:
        sys.exit(1)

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
def analyze(
    target: str | None,
    organization: str | None,
    filter_existing: bool,
    output_format: str,
) -> None:
    """Analyze a single repository or all repositories in an organization."""
    try:
        config_obj = AgentConfig.from_env()
        org_name = resolve_organization_name(organization, config_obj, target)

        if org_name:
            asyncio.run(analyze_organization(org_name, config_obj, filter_existing, output_format))
        elif target:
            asyncio.run(analyze_target_repository(target, config_obj, output_format))
        else:
            click.echo("Error: Must provide either a repository name or --org option", err=True)
            sys.exit(1)

    except Exception as e:
        click.echo(f"Error analyzing: {e}", err=True)
        sys.exit(1)



