from .base import BaseClient
import httpx


class GitHubClient(BaseClient):
    """Client for GitHub API."""

    def __init__(self, token: str):
        super().__init__(base_url="https://api.github.com", token=token)

    async def verify_token(self) -> bool:
        """Verify GitHub token authentication."""
        try:
            response = await self._request("GET", "/user")
            return response.status_code == 200
        except Exception:
            return False

    async def get_user(self) -> dict:
        """Get authenticated user information."""
        response = await self._request("GET", "/user")
        return response.json()

