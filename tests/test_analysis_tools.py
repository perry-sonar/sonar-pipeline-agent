"""Tests for analysis tools."""

import shutil
import tempfile
from pathlib import Path

import pytest

from src.tools.language_detection import detect_languages
from src.tools.build_system_detection import detect_build_systems
from src.tools.test_framework_detection import detect_test_frameworks
from src.tools.coverage_detection import detect_coverage_tools
from src.tools.ci_analysis import analyze_ci_files
from src.tools.project_structure_detection import detect_project_structure
from src.tools.dependency_analysis import extract_dependencies


def create_test_repo(structure: dict) -> Path:
    """Create a temporary test repository structure."""
    temp_dir = Path(tempfile.mkdtemp())
    for path, content in structure.items():
        file_path = temp_dir / path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        if content is not None:
            file_path.write_text(content)
    return temp_dir


@pytest.fixture(autouse=True)
def cleanup_temp_dirs():
    """Cleanup temporary directories after tests."""
    yield
    import tempfile
    import shutil
    import os

    temp_dir = tempfile.gettempdir()
    for item in os.listdir(temp_dir):
        if item.startswith("tmp") and os.path.isdir(os.path.join(temp_dir, item)):
            try:
                shutil.rmtree(os.path.join(temp_dir, item))
            except Exception:
                pass


@pytest.fixture
def python_repo():
    """Create a Python test repository."""
    return create_test_repo(
        {
            "main.py": "print('hello')",
            "test_main.py": "import unittest",
            "requirements.txt": "requests==2.0.0",
            ".github/workflows/ci.yml": "on: push",
        }
    )


@pytest.fixture
def java_repo():
    """Create a Java test repository."""
    return create_test_repo(
        {
            "src/main/java/App.java": "public class App {}",
            "pom.xml": "<project><groupId>test</groupId></project>",
            "src/test/java/AppTest.java": "@Test public void test() {}",
        }
    )


@pytest.fixture
def javascript_repo():
    """Create a JavaScript test repository."""
    return create_test_repo(
        {
            "index.js": "console.log('hello')",
            "package.json": '{"dependencies": {"react": "^18.0.0"}}',
            "test.js": "describe('test', () => {})",
        }
    )


def test_detect_languages_python(python_repo):
    """Test language detection for Python repository."""
    languages = detect_languages(python_repo)
    assert "python" in languages
    shutil.rmtree(python_repo, ignore_errors=True)


def test_detect_languages_java(java_repo):
    """Test language detection for Java repository."""
    languages = detect_languages(java_repo)
    assert "java" in languages
    shutil.rmtree(java_repo, ignore_errors=True)


def test_detect_languages_javascript(javascript_repo):
    """Test language detection for JavaScript repository."""
    languages = detect_languages(javascript_repo)
    assert "javascript" in languages
    shutil.rmtree(javascript_repo, ignore_errors=True)


def test_detect_build_systems_maven(java_repo):
    """Test build system detection for Maven."""
    languages = detect_languages(java_repo)
    build_systems = detect_build_systems(java_repo, languages)
    assert "maven" in build_systems
    shutil.rmtree(java_repo, ignore_errors=True)


def test_detect_build_systems_npm(javascript_repo):
    """Test build system detection for npm."""
    languages = detect_languages(javascript_repo)
    build_systems = detect_build_systems(javascript_repo, languages)
    assert "npm" in build_systems
    shutil.rmtree(javascript_repo, ignore_errors=True)


def test_detect_test_frameworks_python(python_repo):
    """Test test framework detection for Python."""
    languages = detect_languages(python_repo)
    frameworks = detect_test_frameworks(python_repo, languages)
    assert "unittest" in frameworks or "pytest" in frameworks
    shutil.rmtree(python_repo, ignore_errors=True)


def test_detect_coverage_tools_python(python_repo):
    """Test coverage tool detection for Python."""
    languages = detect_languages(python_repo)
    tools = detect_coverage_tools(python_repo, languages)
    assert isinstance(tools, list)
    shutil.rmtree(python_repo, ignore_errors=True)


def test_analyze_ci_files(python_repo):
    """Test CI file analysis."""
    ci_files = analyze_ci_files(python_repo)
    assert ".github/workflows/ci.yml" in ci_files
    shutil.rmtree(python_repo, ignore_errors=True)


def test_detect_project_structure_single_module(java_repo):
    """Test project structure detection for single module."""
    structure = detect_project_structure(java_repo)
    assert structure == "single-module"
    shutil.rmtree(java_repo, ignore_errors=True)


def test_extract_dependencies_npm(javascript_repo):
    """Test dependency extraction for npm."""
    languages = detect_languages(javascript_repo)
    build_systems = detect_build_systems(javascript_repo, languages)
    dependencies = extract_dependencies(javascript_repo, build_systems)
    assert isinstance(dependencies, dict)
    shutil.rmtree(javascript_repo, ignore_errors=True)

