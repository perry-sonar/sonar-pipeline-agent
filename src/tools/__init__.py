"""Repository analysis tools."""

from .repository_discovery import discover_repositories, filter_existing_integrations
from .repository_cloning import clone_repository, cleanup_repository
from .language_detection import detect_languages
from .build_system_detection import detect_build_systems
from .test_framework_detection import detect_test_frameworks
from .coverage_detection import detect_coverage_tools
from .ci_analysis import analyze_ci_files
from .project_structure_detection import detect_project_structure
from .dependency_analysis import extract_dependencies

__all__ = [
    "discover_repositories",
    "filter_existing_integrations",
    "clone_repository",
    "cleanup_repository",
    "detect_languages",
    "detect_build_systems",
    "detect_test_frameworks",
    "detect_coverage_tools",
    "analyze_ci_files",
    "detect_project_structure",
    "extract_dependencies",
]

