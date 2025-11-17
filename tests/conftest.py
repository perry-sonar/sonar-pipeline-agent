import pytest
from src.models.config import AgentConfig


@pytest.fixture
def mock_config() -> AgentConfig:
    """Create a mock configuration for testing."""
    return AgentConfig(
        sonar_token="test_sonar_token",
        sonar_url="https://test.sonarqube.com",
        sonar_organization="test_org",
        github_token="test_github_token",
        llm_provider="openrouter",
        llm_api_key="test_llm_key",
        llm_model="anthropic/claude-3.5-sonnet",
        max_parallel_workers=2,
    )
