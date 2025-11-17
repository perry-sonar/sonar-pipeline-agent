import os
import pytest
from src.models.config import AgentConfig


def test_config_from_env(monkeypatch):
    """Test loading configuration from environment variables."""
    monkeypatch.setenv("SONAR_TOKEN", "test_token")
    monkeypatch.setenv("SONAR_URL", "https://test.com")
    monkeypatch.setenv("SONAR_ORGANIZATION", "test_org")
    monkeypatch.setenv("GITHUB_TOKEN", "github_token")
    monkeypatch.setenv("LLM_PROVIDER", "openrouter")
    monkeypatch.setenv("LLM_API_KEY", "llm_key")
    monkeypatch.setenv("LLM_MODEL", "test-model")
    monkeypatch.setenv("MAX_PARALLEL_WORKERS", "8")

    config = AgentConfig.from_env()

    assert config.sonar_token == "test_token"
    assert config.sonar_url == "https://test.com"
    assert config.sonar_organization == "test_org"
    assert config.github_token == "github_token"
    assert config.llm_provider == "openrouter"
    assert config.llm_api_key == "llm_key"
    assert config.llm_model == "test-model"
    assert config.max_parallel_workers == 8


def test_config_defaults(monkeypatch):
    """Test default values when environment variables are not set."""
    monkeypatch.setenv("SONAR_TOKEN", "test_token")
    monkeypatch.setenv("SONAR_ORGANIZATION", "test_org")
    monkeypatch.setenv("GITHUB_TOKEN", "github_token")
    monkeypatch.setenv("LLM_API_KEY", "llm_key")
    monkeypatch.delenv("SONAR_URL", raising=False)
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.delenv("LLM_MODEL", raising=False)
    monkeypatch.delenv("MAX_PARALLEL_WORKERS", raising=False)

    config = AgentConfig.from_env()

    assert config.sonar_url is None
    assert config.llm_provider == "openrouter"
    assert config.llm_model == "anthropic/claude-3.5-sonnet"
    assert config.max_parallel_workers == 4


def test_config_validation_empty_token():
    """Test that empty tokens are rejected."""
    with pytest.raises(ValueError, match="Token cannot be empty"):
        AgentConfig(
            sonar_token="",
            sonar_organization="test",
            github_token="test",
            llm_api_key="test",
        )


def test_config_mask_secrets(mock_config):
    """Test that secrets are masked in output."""
    masked = mock_config.mask_secrets()

    assert masked["sonar_token"] == "***"
    assert masked["github_token"] == "***"
    assert masked["llm_api_key"] == "***"
    assert masked["sonar_organization"] == "test_org"
    assert masked["llm_provider"] == "openrouter"


def test_config_max_parallel_workers_validation():
    """Test validation of max_parallel_workers."""
    with pytest.raises(Exception):
        AgentConfig(
            sonar_token="test",
            sonar_organization="test",
            github_token="test",
            llm_api_key="test",
            max_parallel_workers=0,
        )

    with pytest.raises(Exception):
        AgentConfig(
            sonar_token="test",
            sonar_organization="test",
            github_token="test",
            llm_api_key="test",
            max_parallel_workers=11,
        )

