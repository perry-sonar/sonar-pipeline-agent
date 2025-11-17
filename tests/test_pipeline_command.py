"""Tests for pipeline command."""

import pytest
import respx
import httpx
from unittest.mock import AsyncMock, MagicMock, patch
from pathlib import Path

from src.cli.commands.pipeline import (
    _discover_repository,
    _update_integration,
    _monitor_pipeline,
    _monitor_with_remediation,
)
from src.models.config import AgentConfig
from src.models.repository import RepositoryContext, RepositoryInfo
from src.models.result import ExecutionResult, RemediationResult
from src.models.strategy import SonarQubeStrategy, WorkflowStructure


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


@pytest.fixture
def sample_repository_context() -> RepositoryContext:
    """Create a sample repository context."""
    return RepositoryContext(
        name="test-repo",
        full_name="test-org/test-repo",
        url="https://github.com/test-org/test-repo.git",
        languages=["Python"],
        build_systems=["pip"],
        test_frameworks=["pytest"],
        coverage_tools=[],
        project_structure="single-module",
        ci_provider="github",
        existing_ci_files=[".github/workflows/ci.yml"],
        dependencies={"python": "3.9"},
    )


@pytest.fixture
def sample_strategy() -> SonarQubeStrategy:
    """Create a sample strategy."""
    return SonarQubeStrategy(
        scanner_type="sonar-scanner-cli",
        project_key="test-org_test-repo",
        organization_key="test-org",
        workflow_structure=WorkflowStructure(),
        confidence_score=0.9,
    )


@pytest.mark.asyncio
@patch("src.cli.commands.pipeline.create_scanner_graph")
async def test_discover_repository_success(
    mock_graph, mock_config, sample_repository_context, tmp_path
):
    """Test successful repository discovery."""
    from pydantic_graph import End

    mock_graph_instance = MagicMock()
    mock_graph.return_value = mock_graph_instance
    
    end_result = End(sample_repository_context)
    end_result.output = sample_repository_context
    mock_graph_instance.run = AsyncMock(return_value=end_result)

    result, error = await _discover_repository(
        "test-org/test-repo", mock_config, tmp_path, "text"
    )

    assert result is not None
    assert error is None
    assert isinstance(result, RepositoryContext)
    assert result.full_name == "test-org/test-repo"


@pytest.mark.asyncio
@patch("src.cli.commands.pipeline.create_scanner_graph")
async def test_discover_repository_failure(mock_graph, mock_config, tmp_path):
    """Test repository discovery failure."""
    from pydantic_graph import End

    mock_graph_instance = MagicMock()
    mock_graph.return_value = mock_graph_instance
    
    end_result = End(None)
    end_result.output = None
    mock_graph_instance.run = AsyncMock(return_value=end_result)

    result, error = await _discover_repository(
        "test-org/test-repo", mock_config, tmp_path, "text"
    )

    assert result is None
    assert error is not None


@pytest.mark.asyncio
@patch("src.cli.commands.pipeline.create_strategy")
@patch("src.cli.commands.pipeline.create_executor_graph")
async def test_update_integration_success(
    mock_graph, mock_strategy, mock_config, sample_repository_context, sample_strategy
):
    """Test successful integration update."""
    from pydantic_graph import End

    mock_strategy.return_value = sample_strategy

    execution_result = ExecutionResult(
        success=True,
        pr_url="https://github.com/test-org/test-repo/pull/1",
        branch_name="sonarqube-integration-test-repo",
        workflow_path=".github/workflows/sonarcloud.yml",
        errors=[],
    )

    mock_graph_instance = MagicMock()
    mock_graph.return_value = mock_graph_instance
    
    end_result = End(execution_result)
    end_result.output = execution_result
    mock_graph_instance.run = AsyncMock(return_value=end_result)

    result = await _update_integration(
        sample_repository_context, mock_config, False, False, "text"
    )

    assert result is not None
    assert isinstance(result, ExecutionResult)
    assert result.success is True
    assert result.pr_url is not None


@pytest.mark.asyncio
@patch("src.cli.commands.pipeline.create_strategy")
@patch("src.tools.dry_run.preview_execution")
async def test_update_integration_dry_run(
    mock_preview, mock_strategy, mock_config, sample_repository_context, sample_strategy
):
    """Test integration update in dry-run mode."""
    from src.models.result import ExecutionPreview

    mock_strategy.return_value = sample_strategy
    mock_preview.return_value = ExecutionPreview(
        workflow_content="test workflow",
        branch_name="test-branch",
        pr_title="Test PR",
        pr_description="Test description",
        secrets_to_create=["SONAR_TOKEN"],
    )

    result = await _update_integration(
        sample_repository_context, mock_config, True, False, "text"
    )

    assert result is not None
    assert isinstance(result, ExecutionResult)
    assert result.success is True
    assert result.branch_name == "test-branch"


@pytest.mark.asyncio
@patch("src.cli.commands.pipeline.monitor_pipeline_simple")
async def test_monitor_pipeline_simple(mock_monitor, mock_config, sample_repository_context):
    """Test simple pipeline monitoring."""
    execution_result = ExecutionResult(
        success=True,
        pr_url="https://github.com/test-org/test-repo/pull/1",
        branch_name="sonarqube-integration-test-repo",
        workflow_path=".github/workflows/sonarcloud.yml",
        errors=[],
    )

    mock_monitor.return_value = "success"

    result = await _monitor_pipeline(
        execution_result,
        sample_repository_context,
        mock_config,
        False,
        5,
        600,
        "text",
    )

    assert result == "success"
    mock_monitor.assert_called_once()


@pytest.mark.asyncio
@patch("src.cli.commands.pipeline.create_remediation_graph")
@patch("src.agents.scanner.analyze_repository")
@patch("src.agents.strategist.create_strategy")
@patch("src.tools.repository_cloning.clone_repository")
async def test_monitor_pipeline_with_remediation(
    mock_clone,
    mock_strategy,
    mock_analyze,
    mock_graph,
    mock_config,
    sample_repository_context,
    sample_strategy,
    tmp_path,
):
    """Test pipeline monitoring with remediation enabled."""
    from pydantic_graph import End

    mock_clone.return_value = tmp_path / "test-repo"
    mock_analyze.return_value = sample_repository_context
    mock_strategy.return_value = sample_strategy

    remediation_result = RemediationResult(
        success=True,
        iterations=1,
        final_status="success",
        failure_history=[],
        applied_fixes=[],
    )

    mock_graph_instance = MagicMock()
    mock_graph.return_value = mock_graph_instance
    end_result = End(remediation_result)
    end_result.output = remediation_result
    mock_graph_instance.run = AsyncMock(return_value=end_result)

    execution_result = ExecutionResult(
        success=True,
        pr_url="https://github.com/test-org/test-repo/pull/1",
        branch_name="sonarqube-integration-test-repo",
        workflow_path=".github/workflows/sonarcloud.yml",
        errors=[],
    )

    with patch("src.cli.commands.pipeline.tempfile.mkdtemp", return_value=str(tmp_path)):
        result = await _monitor_with_remediation(
            execution_result.pr_url,
            execution_result.branch_name,
            sample_repository_context,
            mock_config,
            5,
            "text",
        )

    assert result is not None
    assert isinstance(result, RemediationResult)
    assert result.success is True


@pytest.mark.asyncio
@patch("src.cli.commands.pipeline.monitor_pipeline_simple")
async def test_monitor_pipeline_no_pr_url(mock_monitor, mock_config, sample_repository_context):
    """Test monitoring when PR URL is missing."""
    execution_result = ExecutionResult(
        success=True,
        pr_url=None,
        branch_name="sonarqube-integration-test-repo",
        workflow_path=".github/workflows/sonarcloud.yml",
        errors=[],
    )

    result = await _monitor_pipeline(
        execution_result,
        sample_repository_context,
        mock_config,
        False,
        5,
        600,
        "text",
    )

    assert result is None
    mock_monitor.assert_not_called()


@pytest.mark.asyncio
@respx.mock
@patch("src.cli.commands.pipeline.create_scanner_graph")
@patch("src.cli.commands.pipeline.create_strategy")
@patch("src.cli.commands.pipeline.create_executor_graph")
async def test_pipeline_command_integration(
    mock_executor_graph,
    mock_strategy,
    mock_scanner_graph,
    mock_config,
    sample_repository_context,
    sample_strategy,
    tmp_path,
):
    """Test full pipeline command integration."""
    from pydantic_graph import End

    mock_scanner_instance = MagicMock()
    mock_scanner_graph.return_value = mock_scanner_instance
    scanner_end = End(sample_repository_context)
    scanner_end.output = sample_repository_context
    mock_scanner_instance.run = AsyncMock(return_value=scanner_end)
    
    mock_strategy.return_value = sample_strategy

    execution_result = ExecutionResult(
        success=True,
        pr_url="https://github.com/test-org/test-repo/pull/1",
        branch_name="sonarqube-integration-test-repo",
        workflow_path=".github/workflows/sonarcloud.yml",
        errors=[],
    )

    mock_graph_instance = MagicMock()
    mock_executor_graph.return_value = mock_graph_instance
    end_result = End(execution_result)
    end_result.output = execution_result
    mock_graph_instance.run = AsyncMock(return_value=end_result)

    respx.get("https://api.github.com/repos/test-org/test-repo/actions/runs").mock(
        return_value=httpx.Response(
            200,
            json=[
                {
                    "id": 123,
                    "status": "completed",
                    "conclusion": "success",
                    "head_branch": "sonarqube-integration-test-repo",
                }
            ],
        )
    )

    respx.get("https://api.github.com/repos/test-org/test-repo/actions/runs/123").mock(
        return_value=httpx.Response(
            200,
            json={"id": 123, "status": "completed", "conclusion": "success"},
        )
    )

    with patch("src.cli.commands.pipeline.tempfile.mkdtemp", return_value=str(tmp_path)):
        with patch("src.cli.commands.pipeline.monitor_pipeline_simple") as mock_monitor:
            mock_monitor.return_value = "success"

            from src.cli.commands.pipeline import _run_pipeline_workflow

            await _run_pipeline_workflow(
                "test-org/test-repo",
                mock_config,
                False,
                False,
                True,
                False,
                5,
                600,
                "text",
            )

            mock_monitor.assert_called_once()

