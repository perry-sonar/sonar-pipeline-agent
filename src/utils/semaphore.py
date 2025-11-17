"""Rate-limited semaphore for controlling concurrent API calls."""

import asyncio
from typing import Any, Callable, Coroutine


class RateLimitedSemaphore:
    """Semaphore with rate limiting support."""

    def __init__(self, max_concurrent: int, max_requests_per_second: float = 10.0):
        """Initialize rate-limited semaphore."""
        self.semaphore = asyncio.Semaphore(max_concurrent)
        self.max_requests_per_second = max_requests_per_second
        self.min_interval = 1.0 / max_requests_per_second
        self.last_request_time: float = 0.0

    async def acquire(self) -> None:
        """Acquire semaphore with rate limiting."""
        await self.semaphore.acquire()
        current_time = asyncio.get_event_loop().time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_interval:
            await asyncio.sleep(self.min_interval - time_since_last)
        self.last_request_time = asyncio.get_event_loop().time()

    def release(self) -> None:
        """Release semaphore."""
        self.semaphore.release()

    async def __aenter__(self) -> "RateLimitedSemaphore":
        """Async context manager entry."""
        await self.acquire()
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Async context manager exit."""
        self.release()

