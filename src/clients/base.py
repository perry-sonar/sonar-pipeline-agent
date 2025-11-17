from typing import Any
import httpx
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception,
)


def create_http_client(
    base_url: str,
    token: str | None = None,
    timeout: float = 30.0,
) -> httpx.AsyncClient:
    """Create an HTTP client with authentication."""
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return httpx.AsyncClient(
        base_url=base_url.rstrip("/"),
        headers=headers,
        timeout=timeout,
    )


def _should_retry_http_error(exception: BaseException) -> bool:
    """Determine if HTTP error should be retried."""
    if isinstance(exception, httpx.HTTPStatusError):
        return exception.response.status_code >= 500
    if isinstance(exception, httpx.RequestError):
        return True
    return False


async def make_request(
    client: httpx.AsyncClient,
    method: str,
    path: str,
    max_retries: int = 3,
    backoff: float = 1.0,
    **kwargs: Any,
) -> httpx.Response:
    """Make HTTP request with retry logic using tenacity."""
    @retry(
        stop=stop_after_attempt(max_retries),
        wait=wait_exponential(multiplier=backoff, min=1.0, max=10.0),
        retry=retry_if_exception(_should_retry_http_error),
        reraise=True,
    )
    async def _make_request_with_retry() -> httpx.Response:
        """Make HTTP request with retry logic using tenacity."""
        response = await client.request(method, path, **kwargs)
        response.raise_for_status()
        return response

    return await _make_request_with_retry()
