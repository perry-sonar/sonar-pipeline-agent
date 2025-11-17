"""Parallel processing utilities."""

import asyncio
from typing import TypeVar, Callable, Awaitable, Any, Optional

from ..models.config import AgentConfig

T = TypeVar("T")
R = TypeVar("R")


async def process_items_parallel(
    items: list[T],
    processor: Callable[[T], Awaitable[R]],
    config: AgentConfig,
    error_handler: Optional[Callable[[T, Exception], R]] = None,
) -> list[R]:
    """Process items in parallel with configurable workers."""
    if not config.enable_parallel or len(items) == 1:
        results: list[R] = []
        for item in items:
            try:
                result = await processor(item)
                results.append(result)
            except Exception as e:
                if error_handler:
                    results.append(error_handler(item, e))
                else:
                    raise
        return results

    semaphore = asyncio.Semaphore(config.max_parallel_workers)

    async def process_with_semaphore(item: T) -> R:
        async with semaphore:
            try:
                return await processor(item)
            except Exception as e:
                if error_handler:
                    return error_handler(item, e)
                raise

    tasks = [process_with_semaphore(item) for item in items]
    return list(await asyncio.gather(*tasks, return_exceptions=False))

