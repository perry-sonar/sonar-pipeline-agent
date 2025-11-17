"""Analysis helper functions for CLI commands."""

import asyncio
import tempfile
from pathlib import Path

import click

from ...graphs.scanner_graph import CloneRepository, ScannerState, create_scanner_graph
from ...models.config import AgentConfig
from ...models.repository import RepositoryContext, RepositoryInfo


async def analyze_single_repository(
    repo_info: RepositoryInfo,
    config_obj: AgentConfig,
    output_format: str,
) -> RepositoryContext | None:
    """Analyze a single repository."""
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)

        graph = create_scanner_graph()
        state = ScannerState(
            repository_info=repo_info,
            temp_dir=temp_path,
            config=config_obj,
        )

        result = await graph.run(CloneRepository(), state=state)

        if result.output is None:
            click.echo(f"Error analyzing {repo_info.full_name}: {', '.join(state.errors)}", err=True)
            return None

        return result.output


async def analyze_multiple_repositories(
    repos: list[RepositoryInfo],
    config_obj: AgentConfig,
    output_format: str,
) -> list[RepositoryContext]:
    """Analyze multiple repositories with parallel processing."""
    semaphore = asyncio.Semaphore(config_obj.max_parallel_workers)

    async def analyze_with_semaphore(repo: RepositoryInfo) -> RepositoryContext | None:
        async with semaphore:
            return await analyze_single_repository(repo, config_obj, output_format)

    tasks = [analyze_with_semaphore(repo) for repo in repos]
    results = [r for r in await asyncio.gather(*tasks) if r is not None]
    return results



