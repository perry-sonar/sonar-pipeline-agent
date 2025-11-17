"""Tests for repository discovery."""

import pytest
import respx
import httpx
from src.tools.repository_discovery import (
    discover_repositories,
    detect_sonarqube_integration,
    filter_existing_integrations,
)
from src.models.repository import RepositoryInfo
from tests.conftest import mock_config


@pytest.mark.asyncio
@respx.mock
async def test_discover_repositories_organization(mock_config):
    """Test discovering repositories from an organization."""
    respx.get("https://api.github.com/orgs/testorg/repos").mock(
        return_value=httpx.Response(
            200,
            json=[
                {
                    "name": "repo1",
                    "full_name": "testorg/repo1",
                    "html_url": "https://github.com/testorg/repo1",
                    "default_branch": "main",
                },
                {
                    "name": "repo2",
                    "full_name": "testorg/repo2",
                    "html_url": "https://github.com/testorg/repo2",
                    "default_branch": "master",
                },
            ],
        )
    )

    repos = await discover_repositories(mock_config, organization="testorg")

    assert len(repos) == 2
    assert repos[0].name == "repo1"
    assert repos[0].full_name == "testorg/repo1"
    assert repos[1].name == "repo2"


@pytest.mark.asyncio
@respx.mock
async def test_discover_repositories_user(mock_config):
    """Test discovering repositories from a user."""
    respx.get("https://api.github.com/users/testuser/repos").mock(
        return_value=httpx.Response(
            200,
            json=[
                {
                    "name": "repo1",
                    "full_name": "testuser/repo1",
                    "html_url": "https://github.com/testuser/repo1",
                    "default_branch": "main",
                },
            ],
        )
    )

    repos = await discover_repositories(mock_config, username="testuser")

    assert len(repos) == 1
    assert repos[0].full_name == "testuser/repo1"


@pytest.mark.asyncio
@respx.mock
async def test_detect_sonarqube_integration_workflow(mock_config):
    """Test detecting SonarQube integration in workflow files."""
    repo_info = RepositoryInfo(
        name="testrepo",
        full_name="testorg/testrepo",
        url="https://github.com/testorg/testrepo",
        default_branch="main",
    )

    respx.get("https://api.github.com/repos/testorg/testrepo/contents/.github/workflows").mock(
        return_value=httpx.Response(
            200,
            json=[
                {
                    "type": "file",
                    "name": "sonarcloud.yml",
                    "path": ".github/workflows/sonarcloud.yml",
                },
            ],
        )
    )

    import base64

    content = base64.b64encode(b"uses: SonarSource/sonarcloud-github-action").decode("utf-8")
    respx.get("https://api.github.com/repos/testorg/testrepo/contents/.github/workflows/sonarcloud.yml").mock(
        return_value=httpx.Response(
            200,
            json={
                "type": "file",
                "encoding": "base64",
                "content": content,
            },
        )
    )

    has_integration = await detect_sonarqube_integration(mock_config, repo_info)

    assert has_integration is True


@pytest.mark.asyncio
@respx.mock
async def test_detect_sonarqube_integration_topics(mock_config):
    """Test detecting SonarQube integration via repository topics."""
    repo_info = RepositoryInfo(
        name="testrepo",
        full_name="testorg/testrepo",
        url="https://github.com/testorg/testrepo",
        default_branch="main",
    )

    respx.get("https://api.github.com/repos/testorg/testrepo/contents/.github/workflows").mock(
        return_value=httpx.Response(404)
    )
    respx.get("https://api.github.com/repos/testorg/testrepo").mock(
        return_value=httpx.Response(
            200,
            json={
                "topics": ["sonarqube", "python"],
                "description": "Test repository",
            },
        )
    )

    has_integration = await detect_sonarqube_integration(mock_config, repo_info)

    assert has_integration is True


@pytest.mark.asyncio
@respx.mock
async def test_filter_existing_integrations(mock_config):
    """Test filtering repositories with existing integrations."""
    repos = [
        RepositoryInfo(
            name="repo1",
            full_name="testorg/repo1",
            url="https://github.com/testorg/repo1",
            default_branch="main",
        ),
        RepositoryInfo(
            name="repo2",
            full_name="testorg/repo2",
            url="https://github.com/testorg/repo2",
            default_branch="main",
        ),
    ]

    respx.get("https://api.github.com/repos/testorg/repo1/contents/.github/workflows").mock(
        return_value=httpx.Response(404)
    )
    respx.get("https://api.github.com/repos/testorg/repo1").mock(
        return_value=httpx.Response(200, json={"topics": [], "description": ""})
    )

    respx.get("https://api.github.com/repos/testorg/repo2/contents/.github/workflows").mock(
        return_value=httpx.Response(404)
    )
    respx.get("https://api.github.com/repos/testorg/repo2").mock(
        return_value=httpx.Response(200, json={"topics": ["sonarqube"], "description": ""})
    )

    filtered = await filter_existing_integrations(mock_config, repos)

    assert len(filtered) == 1
    assert filtered[0].name == "repo1"

