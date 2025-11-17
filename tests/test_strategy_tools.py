"""Tests for strategy tools."""

import pytest

from src.models.repository import RepositoryContext
from src.tools.scanner_selection import select_scanner
from src.tools.scanner_validation import validate_scanner_choice
from src.tools.project_key_generation import generate_project_key


def test_select_scanner_dotnet():
    """Test scanner selection for .NET project."""
    context = RepositoryContext(
        name="test",
        full_name="test/test",
        url="https://github.com/test/test.git",
        languages=["csharp"],
        build_systems=[],
        ci_provider="github",
    )
    assert select_scanner(context) == "dotnet-sonarscanner"


def test_select_scanner_maven():
    """Test scanner selection for Maven project."""
    context = RepositoryContext(
        name="test",
        full_name="test/test",
        url="https://github.com/test/test.git",
        languages=["java"],
        build_systems=["maven"],
        ci_provider="github",
    )
    assert select_scanner(context) == "maven-sonarscanner"


def test_select_scanner_javascript():
    """Test scanner selection for JavaScript project."""
    context = RepositoryContext(
        name="test",
        full_name="test/test",
        url="https://github.com/test/test.git",
        languages=["javascript"],
        build_systems=[],
        ci_provider="github",
    )
    assert select_scanner(context) == "sonarqube-scan-action"


def test_select_scanner_python():
    """Test scanner selection for Python project."""
    context = RepositoryContext(
        name="test",
        full_name="test/test",
        url="https://github.com/test/test.git",
        languages=["python"],
        build_systems=[],
        ci_provider="github",
    )
    assert select_scanner(context) == "sonar-scanner-cli"


def test_validate_scanner_dotnet():
    """Test scanner validation for .NET."""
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


def test_validate_scanner_maven():
    """Test scanner validation for Maven."""
    context = RepositoryContext(
        name="test",
        full_name="test/test",
        url="https://github.com/test/test.git",
        languages=["java"],
        build_systems=["maven"],
        ci_provider="github",
    )
    valid, msg = validate_scanner_choice("maven-sonarscanner", context)
    assert valid
    assert "Valid" in msg


def test_validate_scanner_invalid():
    """Test scanner validation for invalid choice."""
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
    assert "requires" in msg.lower()


def test_generate_project_key_single_module():
    """Test project key generation for single-module."""
    key = generate_project_key("my-repo", "my-org", "single-module")
    assert key == "my-org_my-repo"


def test_generate_project_key_monorepo():
    """Test project key generation for monorepo."""
    key = generate_project_key("my-repo", "my-org", "monorepo")
    assert key == "my-org_my-repo_monorepo"


def test_generate_project_key_multimodule():
    """Test project key generation for multi-module."""
    key = generate_project_key("my-repo", "my-org", "multi-module")
    assert key == "my-org_my-repo_multimodule"


def test_generate_project_key_sanitization():
    """Test project key sanitization."""
    key = generate_project_key("my.repo@name", "my-org", "single-module")
    assert "my_org_my_repo_name" in key or "my-org_my_repo_name" in key

