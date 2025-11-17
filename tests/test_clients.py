import pytest
import respx
import httpx
from src.clients.sonarqube import SonarQubeClient
from src.clients.github import GitHubClient
from src.clients.base import RetryableError


@pytest.mark.asyncio
@respx.mock
async def test_sonarqube_verify_connectivity_success():
    """Test successful SonarQube connectivity verification."""
    respx.get("https://test.com/api/system/status").mock(return_value=httpx.Response(200))

    async with SonarQubeClient(url="https://test.com", token="test_token") as client:
        result = await client.verify_connectivity()

    assert result is True
    assert respx.calls.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_sonarqube_verify_connectivity_failure():
    """Test failed SonarQube connectivity verification."""
    respx.get("https://test.com/api/system/status").mock(side_effect=httpx.ConnectError("Connection failed"))

    async with SonarQubeClient(url="https://test.com", token="test_token") as client:
        result = await client.verify_connectivity()

    assert result is False


@pytest.mark.asyncio
@respx.mock
async def test_sonarqube_verify_token_success():
    """Test successful token verification."""
    respx.get("https://test.com/api/authentication/validate").mock(
        return_value=httpx.Response(200, json={"valid": True})
    )

    async with SonarQubeClient(url="https://test.com", token="test_token") as client:
        result = await client.verify_token()

    assert result is True
    assert respx.calls.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_sonarqube_verify_token_failure():
    """Test failed token verification."""
    respx.get("https://test.com/api/authentication/validate").mock(
        return_value=httpx.Response(200, json={"valid": False})
    )

    async with SonarQubeClient(url="https://test.com", token="test_token") as client:
        result = await client.verify_token()

    assert result is False


@pytest.mark.asyncio
@respx.mock
async def test_sonarqube_verify_organization_access_success():
    """Test successful organization access verification."""
    respx.get("https://test.com/api/organizations/search").mock(
        return_value=httpx.Response(
            200,
            json={"organizations": [{"key": "test_org", "name": "Test Org"}]},
        )
    )

    async with SonarQubeClient(url="https://test.com", token="test_token") as client:
        result = await client.verify_organization_access("test_org")

    assert result is True
    assert respx.calls.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_sonarqube_verify_organization_access_not_found():
    """Test organization access verification when organization not found."""
    respx.get("https://test.com/api/organizations/search").mock(
        return_value=httpx.Response(404)
    )

    async with SonarQubeClient(url="https://test.com", token="test_token") as client:
        result = await client.verify_organization_access("test_org")

    assert result is False


@pytest.mark.asyncio
@respx.mock
async def test_github_verify_token_success():
    """Test successful GitHub token verification."""
    respx.get("https://api.github.com/user").mock(return_value=httpx.Response(200))

    async with GitHubClient(token="test_token") as client:
        result = await client.verify_token()

    assert result is True
    assert respx.calls.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_github_get_user():
    """Test getting GitHub user information."""
    respx.get("https://api.github.com/user").mock(
        return_value=httpx.Response(200, json={"login": "testuser", "id": 123})
    )

    async with GitHubClient(token="test_token") as client:
        user = await client.get_user()

    assert user["login"] == "testuser"
    assert user["id"] == 123
    assert respx.calls.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_base_client_retry_logic():
    """Test retry logic in base client."""
    from src.clients.base import BaseClient

    class TestClient(BaseClient):
        async def test_request(self):
            return await self._request("GET", "/test")

    respx.get("https://test.com/test").mock(
        side_effect=[
            httpx.Response(500),
            httpx.Response(500),
            httpx.Response(200),
        ]
    )

    async with TestClient(base_url="https://test.com", max_retries=3) as client:
        response = await client.test_request()

    assert response.status_code == 200
    assert respx.calls.call_count == 3
