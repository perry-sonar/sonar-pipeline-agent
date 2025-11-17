import pytest
import respx
import httpx
from src.clients.sonarqube import (
    verify_connectivity as sonarqube_verify_connectivity,
    verify_token as sonarqube_verify_token,
    verify_organization_access as sonarqube_verify_organization_access,
)
from src.clients.github import verify_token as github_verify_token, get_user as github_get_user
from src.clients.base import create_http_client, make_request


@pytest.mark.asyncio
@respx.mock
async def test_sonarqube_verify_connectivity_success():
    """Test successful SonarQube connectivity verification."""
    respx.get("https://test.com/api/system/status").mock(return_value=httpx.Response(200))

    result = await sonarqube_verify_connectivity("https://test.com", "test_token")

    assert result is True
    assert respx.calls.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_sonarqube_verify_connectivity_failure():
    """Test failed SonarQube connectivity verification."""
    respx.get("https://test.com/api/system/status").mock(
        side_effect=httpx.ConnectError("Connection failed")
    )

    result = await sonarqube_verify_connectivity("https://test.com", "test_token")

    assert result is False


@pytest.mark.asyncio
@respx.mock
async def test_sonarqube_verify_token_success():
    """Test successful token verification."""
    respx.get("https://test.com/api/authentication/validate").mock(
        return_value=httpx.Response(200, json={"valid": True})
    )

    result = await sonarqube_verify_token("https://test.com", "test_token")

    assert result is True
    assert respx.calls.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_sonarqube_verify_token_failure():
    """Test failed token verification."""
    respx.get("https://test.com/api/authentication/validate").mock(
        return_value=httpx.Response(200, json={"valid": False})
    )

    result = await sonarqube_verify_token("https://test.com", "test_token")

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

    result = await sonarqube_verify_organization_access(
        "https://test.com", "test_token", "test_org"
    )

    assert result is True
    assert respx.calls.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_sonarqube_verify_organization_access_not_found():
    """Test organization access verification when organization not found."""
    respx.get("https://test.com/api/organizations/search").mock(
        return_value=httpx.Response(404)
    )

    result = await sonarqube_verify_organization_access(
        "https://test.com", "test_token", "test_org"
    )

    assert result is False


@pytest.mark.asyncio
@respx.mock
async def test_github_verify_token_success():
    """Test successful GitHub token verification."""
    respx.get("https://api.github.com/user").mock(return_value=httpx.Response(200))

    result = await github_verify_token("test_token")

    assert result is True
    assert respx.calls.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_github_get_user():
    """Test getting GitHub user information."""
    respx.get("https://api.github.com/user").mock(
        return_value=httpx.Response(200, json={"login": "testuser", "id": 123})
    )

    user = await github_get_user("test_token")

    assert user["login"] == "testuser"
    assert user["id"] == 123
    assert respx.calls.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_make_request_retry_logic():
    """Test retry logic in make_request function."""
    respx.get("https://test.com/test").mock(
        side_effect=[
            httpx.Response(500),
            httpx.Response(500),
            httpx.Response(200),
        ]
    )

    client = create_http_client("https://test.com")
    try:
        response = await make_request(client, "GET", "/test", max_retries=3)
        assert response.status_code == 200
        assert respx.calls.call_count == 3
    finally:
        await client.aclose()
