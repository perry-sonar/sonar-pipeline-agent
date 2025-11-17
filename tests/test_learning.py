"""Tests for learning system."""

import pytest
from pathlib import Path
from datetime import datetime

from src.models.learning import (
    WorkflowTemplate,
    IntegrationInsight,
    Pattern,
    SuccessStatistics,
)
from src.models.repository import RepositoryContext
from src.models.result import ExecutionResult
from src.models.strategy import SonarQubeStrategy
from src.learning import (
    save_template,
    get_template,
    list_templates,
    find_similar_templates,
    save_insight,
    get_insights,
    record_success,
    record_failure,
    get_statistics,
    update_knowledge_from_result,
    calculate_similarity,
    capture_successful_template,
    find_matching_template,
    reuse_template,
)
from src.learning.storage import create_file_storage_backend


@pytest.fixture
def temp_storage(tmp_path):
    """Create temporary storage backend."""
    from src.learning.storage_paths import get_storage_base_path
    import shutil

    original_base = get_storage_base_path()
    temp_base = tmp_path / "learning"
    temp_base.mkdir(parents=True)

    def _get_base():
        return temp_base

    import src.learning.storage_paths as sp
    original_get_base = sp.get_storage_base_path
    sp.get_storage_base_path = lambda: temp_base

    yield temp_base

    sp.get_storage_base_path = original_get_base


@pytest.fixture
def sample_context():
    """Create sample repository context."""
    return RepositoryContext(
        name="test-repo",
        full_name="test/test-repo",
        url="https://github.com/test/test-repo.git",
        languages=["Python"],
        build_systems=["pip"],
        project_structure="single-module",
        ci_provider="github",
    )


@pytest.fixture
def sample_strategy():
    """Create sample strategy."""
    return SonarQubeStrategy(
        scanner_type="sonar-scanner-cli",
        project_key="test_project",
        organization_key="test_org",
        confidence_score=0.9,
    )


@pytest.fixture
def sample_template(sample_context, sample_strategy):
    """Create sample template."""
    return WorkflowTemplate(
        repository_type="Python_pip_single-module",
        scanner_type="sonar-scanner-cli",
        languages=["Python"],
        build_systems=["pip"],
        project_structure="single-module",
        workflow_content="name: SonarQube\non: [push]\njobs:\n  sonar:\n    runs-on: ubuntu-latest",
        success_count=5,
        failure_count=1,
    )


def test_calculate_similarity(sample_context):
    """Test similarity calculation."""
    context2 = RepositoryContext(
        name="test-repo2",
        full_name="test/test-repo2",
        url="https://github.com/test/test-repo2.git",
        languages=["Python"],
        build_systems=["pip"],
        project_structure="single-module",
        ci_provider="github",
    )

    similarity = calculate_similarity(sample_context, context2)
    assert 0.0 <= similarity <= 1.0
    assert similarity > 0.8


def test_capture_successful_template(sample_context, sample_strategy):
    """Test template capture."""
    result = ExecutionResult(success=True, errors=[])
    workflow_content = "name: Test\non: [push]"

    template = capture_successful_template(
        result, sample_context, sample_strategy, workflow_content
    )

    assert template.repository_type == "Python_pip_single-module"
    assert template.scanner_type == "sonar-scanner-cli"
    assert template.workflow_content == workflow_content
    assert template.success_count == 1


def test_template_storage_save_and_get(temp_storage, sample_template):
    """Test template storage save and get."""
    backend = create_file_storage_backend()
    save_template(sample_template, backend)

    retrieved = get_template(sample_template.id, backend)
    assert retrieved is not None
    assert retrieved.id == sample_template.id
    assert retrieved.scanner_type == sample_template.scanner_type


def test_template_storage_list(temp_storage, sample_template):
    """Test template storage list."""
    backend = create_file_storage_backend()
    save_template(sample_template, backend)

    templates = list_templates(backend)
    assert len(templates) == 1
    assert templates[0].id == sample_template.id


def test_find_matching_template(temp_storage, sample_context, sample_template):
    """Test template matching."""
    backend = create_file_storage_backend()
    save_template(sample_template, backend)

    template = find_matching_template(
        sample_context, "sonar-scanner-cli", backend, min_similarity=0.5
    )

    assert template is not None
    assert template.id == sample_template.id


def test_reuse_template(sample_template, sample_context, sample_strategy):
    """Test template reuse."""
    reused_content = reuse_template(sample_template, sample_context, sample_strategy)
    assert "test_project" in reused_content or "test_org" in reused_content


def test_insight_storage(temp_storage):
    """Test insight storage."""
    backend = create_file_storage_backend()

    insight = IntegrationInsight(
        repository_type="Python_pip_single-module",
        scanner_type="sonar-scanner-cli",
        success=True,
        key_findings=["Success"],
    )

    save_insight(insight, backend)
    insights = get_insights(backend=backend)
    assert len(insights) == 1
    assert insights[0].id == insight.id


def test_success_tracker(temp_storage):
    """Test success tracking."""
    backend = create_file_storage_backend()

    record_success("Python_pip_single-module", "sonar-scanner-cli", backend, iterations=2)
    record_success("Python_pip_single-module", "sonar-scanner-cli", backend, iterations=1)
    record_failure("Python_pip_single-module", "sonar-scanner-cli", "Error", backend, iterations=3)

    stats = get_statistics("Python_pip_single-module", "sonar-scanner-cli", backend)
    assert stats is not None
    assert stats.total_attempts == 3
    assert stats.successful == 2
    assert stats.failed == 1
    assert stats.success_rate == 2.0 / 3.0


def test_knowledge_updater(temp_storage, sample_context, sample_strategy):
    """Test knowledge updater."""
    backend = create_file_storage_backend()

    result = ExecutionResult(success=True, errors=[])
    workflow_content = "name: Test\non: [push]"

    update_knowledge_from_result(
        result, sample_context, sample_strategy, workflow_content, iterations=1, backend=backend
    )

    stats = get_statistics("Python_pip_single-module", "sonar-scanner-cli", backend)
    assert stats is not None
    assert stats.successful == 1

