from .base import BaseClient
import httpx


class SonarQubeClient(BaseClient):
    """Client for SonarQube API."""

    def __init__(self, url: str, token: str):
        super().__init__(base_url=url, token=token)

    async def verify_connectivity(self) -> bool:
        """Verify SonarQube connectivity."""
        try:
            response = await self._request("GET", "/api/system/status")
            return response.status_code == 200
        except Exception:
            return False

    async def verify_token(self) -> bool:
        """Verify SonarQube token authentication."""
        try:
            response = await self._request("GET", "/api/authentication/validate")
            data = response.json()
            return data.get("valid", False)
        except Exception:
            return False

    async def verify_organization_access(self, org_key: str) -> bool:
        """Verify access to organization."""
        try:
            response = await self._request(
                "GET", "/api/organizations/search", params={"organizations": org_key}
            )
            data = response.json()
            orgs = data.get("organizations", [])
            return any(org.get("key") == org_key for org in orgs)
        except httpx.HTTPStatusError as e:
            if e.response.status_code in (404, 403):
                return False
            raise
        except Exception:
            return False

