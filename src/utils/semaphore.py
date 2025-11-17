"""Rate-limited semaphore for controlling concurrent API calls."""

import asyncio
from contextlib import asynccontextmanager
from typing import Callable, AsyncContextManager, AsyncGenerator


def create_rate_limited_semaphore(
    max_concurrent: int, max_requests_per_second: float = 10.0
) -> tuple[Callable[[], None], Callable[[], None], AsyncContextManager[None]]:
    """Create a rate-limited semaphore using functional patterns.
    
    Returns a tuple of (acquire_fn, release_fn, context_manager).
    State is encapsulated in closures.
    """
    semaphore = asyncio.Semaphore(max_concurrent)
    min_interval = 1.0 / max_requests_per_second
    last_request_time: list[float] = [0.0]

    async def acquire() -> None:
        """Acquire semaphore with rate limiting."""
        await semaphore.acquire()
        current_time = asyncio.get_event_loop().time()
        time_since_last = current_time - last_request_time[0]
        if time_since_last < min_interval:
            await asyncio.sleep(min_interval - time_since_last)
        last_request_time[0] = asyncio.get_event_loop().time()

    def release() -> None:
        """Release semaphore."""
        semaphore.release()

    @asynccontextmanager
    async def context_manager() -> AsyncGenerator[None, None]:
        """Async context manager for rate-limited semaphore."""
        await acquire()
        try:
            yield None
        finally:
            release()

    return acquire, release, context_manager()


def create_rate_limited_context_manager(
    max_concurrent: int, max_requests_per_second: float = 10.0
) -> AsyncContextManager[None]:
    """Create a rate-limited semaphore context manager.
    
    Convenience function that returns just the context manager.
    """
    _, _, context_manager = create_rate_limited_semaphore(
        max_concurrent, max_requests_per_second
    )
    return context_manager

