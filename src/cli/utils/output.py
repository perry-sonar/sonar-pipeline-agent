"""Output formatting utilities for CLI commands."""

import json
import sys
from datetime import datetime
from pathlib import Path

import click

from ...models.repository import RepositoryContext, RepositoryInfo


def format_config_output(config_dict: dict[str, str], output_format: str) -> None:
    """Format and output configuration."""
    if output_format == "json":
        click.echo(json.dumps(config_dict, indent=2))
    else:
        click.echo("Configuration:")
        for key, value in config_dict.items():
            click.echo(f"  {key}: {value}")


def format_preflight_output(results: list, output_format: str) -> None:
    """Format and output preflight check results."""
    if output_format == "json":
        click.echo(json.dumps([r.model_dump() for r in results], indent=2))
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


def write_discover_jsonl(repos: list[RepositoryInfo], org_name: str) -> Path:
    """Write discovered repositories to JSONL file."""
    files_dir = Path("/app/files")
    files_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    jsonl_path = files_dir / f"discover_{org_name}_{timestamp}.jsonl"

    with jsonl_path.open("w") as f:
        for repo in repos:
            f.write(json.dumps(repo.model_dump()) + "\n")

    return jsonl_path


def format_discover_output(repos: list[RepositoryInfo], output_format: str, org_name: str) -> None:
    """Format and output discovered repositories."""
    if output_format == "json":
        jsonl_path = write_discover_jsonl(repos, org_name)
        click.echo(f"Wrote {len(repos)} repositories to {jsonl_path}")
    else:
        click.echo(f"Found {len(repos)} repositories:")
        for repo in repos:
            status = "✓" if repo.has_sonarqube else "✗"
            click.echo(f"  {status} {repo.full_name}")


def write_analyze_jsonl(contexts: list[RepositoryContext], prefix: str) -> Path:
    """Write analysis results to JSONL file."""
    files_dir = Path("/app/files")
    files_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    jsonl_path = files_dir / f"analyze_{prefix}_{timestamp}.jsonl"

    with jsonl_path.open("w") as f:
        for context in contexts:
            f.write(json.dumps(context.model_dump()) + "\n")

    return jsonl_path


def format_analyze_single_output(context: RepositoryContext, output_format: str) -> None:
    """Format and output single repository analysis."""
    if output_format == "json":
        repo_safe_name = context.full_name.replace("/", "_")
        jsonl_path = write_analyze_jsonl([context], repo_safe_name)
        click.echo(f"Wrote analysis to {jsonl_path}")
    else:
        click.echo(f"Repository: {context.full_name}")
        click.echo(f"Languages: {', '.join(context.languages) if context.languages else 'None'}")
        click.echo(f"Build Systems: {', '.join(context.build_systems) if context.build_systems else 'None'}")
        click.echo(f"Test Frameworks: {', '.join(context.test_frameworks) if context.test_frameworks else 'None'}")
        click.echo(f"Coverage Tools: {', '.join(context.coverage_tools) if context.coverage_tools else 'None'}")
        click.echo(f"Project Structure: {context.project_structure}")
        click.echo(f"CI Files: {', '.join(context.existing_ci_files) if context.existing_ci_files else 'None'}")


def format_analyze_multiple_output(contexts: list[RepositoryContext], output_format: str, org_name: str) -> None:
    """Format and output multiple repository analyses."""
    if output_format == "json":
        org_safe_name = org_name.replace("/", "_")
        jsonl_path = write_analyze_jsonl(contexts, f"org_{org_safe_name}")
        click.echo(f"Wrote {len(contexts)} analyses to {jsonl_path}")
    else:
        click.echo(f"\nAnalyzed {len(contexts)} repositories:")
        for context in contexts:
            click.echo(f"\nRepository: {context.full_name}")
            click.echo(f"  Languages: {', '.join(context.languages) if context.languages else 'None'}")
            click.echo(f"  Build Systems: {', '.join(context.build_systems) if context.build_systems else 'None'}")

