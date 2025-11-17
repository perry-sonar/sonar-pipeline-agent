"""Parallel orchestrator for repository processing."""

import threading
from typing import Callable, Awaitable

from ..models.config import AgentConfig
from ..models.result import IntegrationResult
from ...utils.parallel import process_items_parallel
from ...utils.error_handling import handle_parallel_error
from ...utils.progress import (
    report_progress_start,
    report_progress_update,
    report_progress_complete,
)


def _create_counter() -> tuple[Callable[[], int], Callable[[], None]]:
    """Create thread-safe counter functions."""
    count = 0
    lock = threading.Lock()

    def get_count() -> int:
        """Get current count."""
        with lock:
            return count

    def increment() -> None:
        """Increment count."""
        nonlocal count
        with lock:
            count += 1

    return get_count, increment


async def process_repositories_parallel(
    repositories: list[str],
    processor: Callable[[str], Awaitable[IntegrationResult]],
    config: AgentConfig,
    quiet: bool = False,
) -> list[IntegrationResult]:
    """Process multiple repositories in parallel with progress reporting."""
    total = len(repositories)
    report_progress_start(total, quiet=quiet)

    get_count, increment = _create_counter()

    async def process_with_progress(repo: str) -> IntegrationResult:
        """Process repository with progress reporting."""
        try:
            report_progress_update(
                current=get_count(),
                total=total,
                repository=repo,
                status="analyzing",
                message="Starting analysis",
                quiet=quiet,
            )
            result = await processor(repo)
            increment()
            report_progress_update(
                current=get_count(),
                total=total,
                repository=repo,
                status="complete" if result.success else "error",
                message="Completed" if result.success else f"Failed: {', '.join(result.errors)}",
                quiet=quiet,
            )
            return result
        except Exception as e:
            error_result = handle_parallel_error(repo, e)
            increment()
            report_progress_update(
                current=get_count(),
                total=total,
                repository=repo,
                status="error",
                message=f"Error: {str(e)}",
                quiet=quiet,
            )
            return error_result

    results = await process_items_parallel(
        repositories,
        process_with_progress,
        config,
        error_handler=handle_parallel_error,
    )

    report_progress_complete(len(results), total, quiet=quiet)
    return results


async def process_single_repository(
    repository: str,
    processor: Callable[[str], Awaitable[IntegrationResult]],
) -> IntegrationResult:
    """Process a single repository."""
    try:
        return await processor(repository)
    except Exception as e:
        return handle_parallel_error(repository, e)

