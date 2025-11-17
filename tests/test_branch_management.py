"""Tests for branch management."""

import pytest
import respx
from httpx import Response

from src.tools.branch_management import generate_branch_name


def test_generate_branch_name() -> None:
    """Test branch name generation."""
    branch_name = generate_branch_name("test-repo")
    assert branch_name.startswith("sonarqube-integration-")
    assert len(branch_name) > len("sonarqube-integration-")


@pytest.mark.asyncio
@respx.mock
async def test_ensure_branch_exists_new_branch() -> None:
    """Test ensuring branch exists when it doesn't."""
    from src.tools.branch_management import ensure_branch_exists

    respx.get("https://api.github.com/repos/test/repo").mock(
        return_value=Response(200, json={"default_branch": "main"})
    )
    respx.get("https://api.github.com/repos/test/repo/branches/test-branch").mock(
        return_value=Response(404)
    )
    respx.get("https://api.github.com/repos/test/repo/git/ref/heads/main").mock(
        return_value=Response(200, json={"object": {"sha": "abc123"}})
    )
    respx.post("https://api.github.com/repos/test/repo/git/refs").mock(
        return_value=Response(201)
    )

    result = await ensure_branch_exists("token", "test/repo", "test-branch")
    assert result is True

