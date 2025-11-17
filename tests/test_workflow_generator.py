"""Tests for workflow generator."""

import pytest

from src.models.repository import RepositoryContext
from src.models.strategy import SonarQubeStrategy, WorkflowStructure
from src.tools.workflow_generator import generate_workflow


@pytest.fixture
def dotnet_strategy() -> SonarQubeStrategy:
    """Create .NET strategy."""
    return SonarQubeStrategy(
        scanner_type="dotnet-sonarscanner",
        project_key="test-org_test-project",
        organization_key="test-org",
        workflow_structure=WorkflowStructure(
            quality_gate=True,
            coverage_reporting=True,
        ),
        confidence_score=0.9,
    )


@pytest.fixture
def dotnet_context() -> RepositoryContext:
    """Create .NET repository context."""
    return RepositoryContext(
        name="test-project",
        full_name="test-org/test-project",
        url="https://github.com/test-org/test-project.git",
        languages=["C#"],
        build_systems=["dotnet"],
        test_frameworks=["xunit"],
        coverage_tools=["coverlet"],
        ci_provider="github",
        dependencies={"dotnet": "8.0.x"},
    )


@pytest.fixture
def maven_strategy() -> SonarQubeStrategy:
    """Create Maven strategy."""
    return SonarQubeStrategy(
        scanner_type="maven-sonarscanner",
        project_key="test-org_test-project",
        organization_key="test-org",
        workflow_structure=WorkflowStructure(
            quality_gate=True,
            coverage_reporting=False,
        ),
        confidence_score=0.9,
    )


@pytest.fixture
def maven_context() -> RepositoryContext:
    """Create Maven repository context."""
    return RepositoryContext(
        name="test-project",
        full_name="test-org/test-project",
        url="https://github.com/test-org/test-project.git",
        languages=["Java"],
        build_systems=["maven"],
        test_frameworks=["junit"],
        ci_provider="github",
        dependencies={"java": "17"},
    )


def test_generate_dotnet_workflow(dotnet_strategy: SonarQubeStrategy, dotnet_context: RepositoryContext) -> None:
    """Test .NET workflow generation."""
    workflow = generate_workflow(dotnet_strategy, dotnet_context)
    
    assert "name: SonarQube Analysis" in workflow
    assert "dotnet sonarscanner" in workflow
    assert "test-org_test-project" in workflow
    assert "test-org" in workflow
    assert "ubuntu-latest" in workflow
    assert ".github/workflows/sonarcloud.yml" not in workflow


def test_generate_maven_workflow(maven_strategy: SonarQubeStrategy, maven_context: RepositoryContext) -> None:
    """Test Maven workflow generation."""
    workflow = generate_workflow(maven_strategy, maven_context)
    
    assert "name: SonarQube Analysis" in workflow
    assert "mvn clean verify sonar:sonar" in workflow
    assert "test-org_test-project" in workflow
    assert "test-org" in workflow
    assert "ubuntu-latest" in workflow


def test_generate_nodejs_workflow() -> None:
    """Test Node.js workflow generation."""
    strategy = SonarQubeStrategy(
        scanner_type="sonarqube-scan-action",
        project_key="test-org_test-project",
        organization_key="test-org",
        workflow_structure=WorkflowStructure(),
        confidence_score=0.9,
    )
    context = RepositoryContext(
        name="test-project",
        full_name="test-org/test-project",
        url="https://github.com/test-org/test-project.git",
        languages=["JavaScript"],
        build_systems=["npm"],
        ci_provider="github",
        dependencies={"node": "20.x"},
    )
    
    workflow = generate_workflow(strategy, context)
    
    assert "name: SonarQube Analysis" in workflow
    assert "sonarsource/sonarcloud-github-action" in workflow
    assert "test-org_test-project" in workflow


def test_generate_cli_workflow() -> None:
    """Test CLI workflow generation."""
    strategy = SonarQubeStrategy(
        scanner_type="sonar-scanner-cli",
        project_key="test-org_test-project",
        organization_key="test-org",
        workflow_structure=WorkflowStructure(),
        confidence_score=0.9,
    )
    context = RepositoryContext(
        name="test-project",
        full_name="test-org/test-project",
        url="https://github.com/test-org/test-project.git",
        languages=["Python"],
        build_systems=[],
        ci_provider="github",
    )
    
    workflow = generate_workflow(strategy, context)
    
    assert "name: SonarQube Analysis" in workflow
    assert "sonar-scanner" in workflow
    assert "test-org_test-project" in workflow

