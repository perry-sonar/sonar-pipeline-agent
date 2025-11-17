import pytest
import respx
import httpx
from src.models.config import AgentConfig
from src.models.result import PreflightResult
from src.utils.validation import (
    check_sonarqube_connectivity,
    check_sonarqube_authentication,
    check_organization_access,
    check_github_authentication,
    check_llm_connectivity,
    run_all_preflight_checks,
)


@pytest.fixture
def config():
    """Create test configuration."""
    return AgentConfig(
        sonar_token="test_token",
        sonar_url="https://test.sonarqube.com",
        sonar_organization="test_org",
        github_token="test_github_token",
        llm_provider="openrouter",
        llm_api_key="test_llm_key",
        llm_model="test-model",
    )


@pytest.mark.asyncio
@respx.mock
async def test_check_sonarqube_connectivity_success(config):
    """Test successful SonarQube connectivity check."""
    respx.get("https://test.sonarqube.com/api/system/status").mock(
        return_value=httpx.Response(200)
    )

    result = await check_sonarqube_connectivity(config)

    assert result.success is True
    assert "Successfully connected" in result.message
    assert result.error is None
    assert respx.calls.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_check_sonarqube_connectivity_failure(config):
    """Test failed SonarQube connectivity check."""
    respx.get("https://test.sonarqube.com/api/system/status").mock(
        side_effect=httpx.ConnectError("Connection failed")
    )

    result = await check_sonarqube_connectivity(config)

    assert result.success is False
    assert "Failed to connect" in result.message


@pytest.mark.asyncio
@respx.mock
async def test_check_sonarqube_authentication_success(config):
    """Test successful SonarQube authentication check."""
    respx.get("https://test.sonarqube.com/api/authentication/validate").mock(
        return_value=httpx.Response(200, json={"valid": True})
    )

    result = await check_sonarqube_authentication(config)

    assert result.success is True
    assert "successful" in result.message.lower()


@pytest.mark.asyncio
@respx.mock
async def test_check_sonarqube_authentication_failure(config):
    """Test failed SonarQube authentication check."""
    respx.get("https://test.sonarqube.com/api/authentication/validate").mock(
        return_value=httpx.Response(200, json={"valid": False})
    )

    result = await check_sonarqube_authentication(config)

    assert result.success is False
    assert "failed" in result.message.lower()


@pytest.mark.asyncio
@respx.mock
async def test_check_github_authentication_success(config):
    """Test successful GitHub authentication check."""
    respx.get("https://api.github.com/user").mock(return_value=httpx.Response(200))

    result = await check_github_authentication(config)

    assert result.success is True
    assert "successful" in result.message.lower()


@pytest.mark.asyncio
@respx.mock
async def test_check_organization_access_success(config):
    """Test successful organization access check."""
    respx.get("https://test.sonarqube.com/api/organizations/search").mock(
        return_value=httpx.Response(
            200, json={"organizations": [{"key": "test_org", "name": "Test Org"}]}
        )
    )

    result = await check_organization_access(config)

    assert result.success is True
    assert "verified" in result.message.lower()


@pytest.mark.asyncio
@respx.mock
async def test_check_organization_access_failure(config):
    """Test failed organization access check."""
    respx.get("https://test.sonarqube.com/api/organizations/search").mock(
        return_value=httpx.Response(404)
    )

    result = await check_organization_access(config)

    assert result.success is False
    assert "Cannot access" in result.message


@pytest.mark.asyncio
@respx.mock
async def test_check_llm_connectivity_success(config):
    """Test successful LLM connectivity check."""
    respx.get("https://openrouter.ai/api/v1/models").mock(return_value=httpx.Response(200))

    result = await check_llm_connectivity(config)

    assert result.success is True
    assert "Connected" in result.message


@pytest.mark.asyncio
@respx.mock
async def test_check_llm_connectivity_failure(config):
    """Test failed LLM connectivity check."""
    respx.get("https://openrouter.ai/api/v1/models").mock(
        return_value=httpx.Response(401)
    )

    result = await check_llm_connectivity(config)

    assert result.success is False
    assert "Failed to connect" in result.message


@pytest.mark.asyncio
@respx.mock
async def test_run_all_checks(config):
    """Test running all preflight checks."""
    respx.get("https://test.sonarqube.com/api/system/status").mock(
        return_value=httpx.Response(200)
    )
    respx.get("https://test.sonarqube.com/api/authentication/validate").mock(
        return_value=httpx.Response(200, json={"valid": True})
    )
    respx.get("https://test.sonarqube.com/api/organizations/search").mock(
        return_value=httpx.Response(
            200, json={"organizations": [{"key": "test_org"}]}
        )
    )
    respx.get("https://api.github.com/user").mock(return_value=httpx.Response(200))
    respx.get("https://openrouter.ai/api/v1/models").mock(return_value=httpx.Response(200))

    results = await run_all_preflight_checks(config)

    assert len(results) == 5
    assert all(isinstance(r, PreflightResult) for r in results)
    assert all(r.success for r in results)
