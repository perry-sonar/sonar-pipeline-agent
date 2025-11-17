import asyncio
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

import click

from ..agents.scanner import analyze_repository
from ..graphs.scanner_graph import CloneRepository, ScannerState, create_scanner_graph
from ..models.config import AgentConfig
from ..models.repository import RepositoryInfo
from ..tools.repository_discovery import discover_repositories, filter_existing_integrations
from ..utils.validation import PreflightChecker


@click.group()
@click.version_option(version="0.1.0")
def cli() -> None:
    """SonarQube Pipeline Agent - Intelligent CI/CD integration."""
    pass


@cli.command()
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["json", "text"], case_sensitive=False),
    default="text",
    help="Output format",
)
def config(output_format: str) -> None:
    """Show current configuration (secrets masked)."""
    try:
        config_obj = AgentConfig.from_env()
        masked = config_obj.mask_secrets()

        if output_format == "json":
            click.echo(json.dumps(masked, indent=2))
        else:
            click.echo("Configuration:")
            for key, value in masked.items():
                click.echo(f"  {key}: {value}")
    except Exception as e:
        click.echo(f"Error loading configuration: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["json", "text"], case_sensitive=False),
    default="text",
    help="Output format",
)
def preflight(output_format: str) -> None:
    """Run preflight checks."""
    try:
        config_obj = AgentConfig.from_env()
        checker = PreflightChecker(config_obj)
        results = asyncio.run(checker.run_all_checks())

        if output_format == "json":
            click.echo(
                json.dumps(
                    [r.model_dump() for r in results],
                    indent=2,
                )
            )
        else:
            click.echo("Preflight Checks:")
            all_passed = True
            for result in results:
                status = "✓" if result.success else "✗"
                color = "green" if result.success else "red"
                click.echo(
                    f"  {status} {result.check_name}: {click.style(result.message, fg=color)}"
                )
                if result.error:
                    click.echo(f"    Error: {result.error}", err=True)
                if not result.success:
                    all_passed = False

            if not all_passed:
                sys.exit(1)
    except Exception as e:
        click.echo(f"Error running preflight checks: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option(
    "--dry-run",
    is_flag=True,
    default=False,
    help="Enable dry-run mode (preview without creating PRs)",
)
def integrate(dry_run: bool) -> None:
    """Run integration workflow (not yet implemented)."""
    click.echo("Integration workflow not yet implemented in Milestone 1")
    if dry_run:
        click.echo("Dry-run mode enabled")


@cli.command()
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

        if not organization and not username:
            if config_obj.github_organization:
                organization = config_obj.github_organization
            else:
                click.echo("Error: Either --org or --user must be provided, or set GITHUB_ORGANIZATION in .env", err=True)
                sys.exit(1)

        repos = asyncio.run(
            discover_repositories(
                config_obj,
                organization=organization,
                username=username,
            )
        )

        if filter_existing:
            repos = asyncio.run(filter_existing_integrations(config_obj, repos))

        if output_format == "json":
            click.echo(json.dumps([r.model_dump() for r in repos], indent=2))
        else:
            click.echo(f"Found {len(repos)} repositories:")
            for repo in repos:
                status = "✓" if repo.has_sonarqube else "✗"
                click.echo(f"  {status} {repo.full_name}")

    except Exception as e:
        click.echo(f"Error discovering repositories: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("repository", required=True)
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["json", "text"], case_sensitive=False),
    default="text",
    help="Output format",
)
def analyze(repository: str, output_format: str) -> None:
    """Analyze a single repository."""
    try:
        config_obj = AgentConfig.from_env()

        full_name = repository if "/" in repository else f"{repository}/{repository}"
        repo_info = RepositoryInfo(
            name=full_name.split("/")[-1],
            full_name=full_name,
            url=f"https://github.com/{full_name}.git",
            default_branch="main",
            ci_provider="github",
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            clone_path = temp_path / repo_info.name

            graph = create_scanner_graph()
            state = ScannerState(
                repository_info=repo_info,
                temp_dir=temp_path,
            )

            result = asyncio.run(graph.run(CloneRepository(), state=state))

            if result.output is None:
                click.echo(f"Error analyzing repository: {', '.join(state.errors)}", err=True)
                sys.exit(1)

            context = result.output

            if output_format == "json":
                click.echo(json.dumps(context.model_dump(), indent=2))
            else:
                click.echo(f"Repository: {context.full_name}")
                click.echo(f"Languages: {', '.join(context.languages) if context.languages else 'None'}")
                click.echo(f"Build Systems: {', '.join(context.build_systems) if context.build_systems else 'None'}")
                click.echo(f"Test Frameworks: {', '.join(context.test_frameworks) if context.test_frameworks else 'None'}")
                click.echo(f"Coverage Tools: {', '.join(context.coverage_tools) if context.coverage_tools else 'None'}")
                click.echo(f"Project Structure: {context.project_structure}")
                click.echo(f"CI Files: {', '.join(context.existing_ci_files) if context.existing_ci_files else 'None'}")

    except Exception as e:
        click.echo(f"Error analyzing repository: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    cli()

