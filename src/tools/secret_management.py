"""Secret management utilities."""

from ..clients.github import create_secret, secret_exists


async def ensure_secret_exists(
    token: str,
    repo: str,
    secret_name: str,
    secret_value: str,
) -> bool:
    """Ensure secret exists, create if it doesn't."""
    if await secret_exists(token, repo, secret_name):
        return True

    return await create_secret(token, repo, secret_name, secret_value)

