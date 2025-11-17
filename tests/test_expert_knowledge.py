"""Tests for expert knowledge tools."""

import pytest

from src.models.repository import RepositoryContext
from src.tools.expert_knowledge import (
    search_documentation,
    get_best_practices,
    troubleshoot_error,
)
from src.tools.scanner_validation import validate_scanner_choice


def test_search_documentation():
    """Test documentation search."""
    results = search_documentation("dotnet scanner")
    assert len(results) > 0
    assert any("dotnet" in result["content"].lower() for result in results)


def test_search_documentation_empty():
    """Test documentation search with empty query."""
    results = search_documentation("")
    assert isinstance(results, list)


def test_validate_scanner_choice_valid():
    """Test scanner validation with valid choice."""
    context = RepositoryContext(
        name="test",
        full_name="test/test",
        url="https://github.com/test/test.git",
        languages=["csharp"],
        build_systems=[],
        ci_provider="github",
    )
    valid, msg = validate_scanner_choice("dotnet-sonarscanner", context)
    assert valid
    assert "Valid" in msg


def test_validate_scanner_choice_invalid():
    """Test scanner validation with invalid choice."""
    context = RepositoryContext(
        name="test",
        full_name="test/test",
        url="https://github.com/test/test.git",
        languages=["python"],
        build_systems=[],
        ci_provider="github",
    )
    valid, msg = validate_scanner_choice("dotnet-sonarscanner", context)
    assert not valid


def test_get_best_practices():
    """Test best practices retrieval."""
    practices = get_best_practices("java", "maven")
    assert isinstance(practices, list)
    assert len(practices) > 0


def test_get_best_practices_unknown():
    """Test best practices for unknown combination."""
    practices = get_best_practices("unknown", "unknown")
    assert isinstance(practices, list)
    assert len(practices) > 0


def test_troubleshoot_error_authentication():
    """Test troubleshooting for authentication error."""
    result = troubleshoot_error("authentication failed")
    assert "token" in result.lower() or "SONAR_TOKEN" in result


def test_troubleshoot_error_project_key():
    """Test troubleshooting for project key error."""
    result = troubleshoot_error("project key already exists")
    assert "unique" in result.lower() or "exists" in result.lower()


def test_troubleshoot_error_generic():
    """Test troubleshooting for generic error."""
    result = troubleshoot_error("some random error")
    assert isinstance(result, str)
    assert len(result) > 0

