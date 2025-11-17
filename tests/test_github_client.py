"""Tests for GitHub client repository discovery methods."""

import pytest
import respx
import httpx
from src.clients.github import (
    list_organization_repos,
    list_user_repos,
    get_repository,
    get_repository_contents,
)


@pytest.mark.asyncio
@respx.mock
async def test_list_organization_repos():
    """Test listing organization repositories."""
    respx.get("https://api.github.com/orgs/testorg/repos").mock(
        return_value=httpx.Response(
            200,
            json=[
                {
                    "name": "repo1",
                    "full_name": "testorg/repo1",
                    "html_url": "https://github.com/testorg/repo1",
                },
            ],
        )
    )

    repos = await list_organization_repos("test_token", "testorg")

    assert len(repos) == 1
    assert repos[0]["name"] == "repo1"


@pytest.mark.asyncio
@respx.mock
async def test_list_organization_repos_pagination():
    """Test listing organization repositories with pagination."""
    respx.get("https://api.github.com/orgs/testorg/repos").mock(
        side_effect=[
            httpx.Response(
                200,
                json=[{"name": f"repo{i}", "full_name": f"testorg/repo{i}"} for i in range(100)],
            ),
            httpx.Response(
                200,
                json=[{"name": "repo100", "full_name": "testorg/repo100"}],
            ),
        ]
    )

    repos = await list_organization_repos("test_token", "testorg", per_page=100)

    assert len(repos) == 101


@pytest.mark.asyncio
@respx.mock
async def test_list_user_repos():
    """Test listing user repositories."""
    respx.get("https://api.github.com/users/testuser/repos").mock(
        return_value=httpx.Response(
            200,
            json=[
                {
                    "name": "repo1",
                    "full_name": "testuser/repo1",
                    "html_url": "https://github.com/testuser/repo1",
                },
            ],
        )
    )

    repos = await list_user_repos("test_token", "testuser")

    assert len(repos) == 1
    assert repos[0]["name"] == "repo1"


@pytest.mark.asyncio
@respx.mock
async def test_get_repository():
    """Test getting a single repository."""
    respx.get("https://api.github.com/repos/testorg/testrepo").mock(
        return_value=httpx.Response(
            200,
            json={
                "name": "testrepo",
                "full_name": "testorg/testrepo",
                "topics": ["python", "testing"],
            },
        )
    )

    repo = await get_repository("test_token", "testorg/testrepo")

    assert repo["name"] == "testrepo"
    assert repo["topics"] == ["python", "testing"]


@pytest.mark.asyncio
@respx.mock
async def test_get_repository_contents():
    """Test getting repository contents."""
    respx.get("https://api.github.com/repos/testorg/testrepo/contents/path/to/file").mock(
        return_value=httpx.Response(
            200,
            json={
                "type": "file",
                "name": "file.txt",
                "path": "path/to/file.txt",
            },
        )
    )

    contents = await get_repository_contents("test_token", "testorg/testrepo", "path/to/file")

    assert len(contents) == 1
    assert contents[0]["name"] == "file.txt"

