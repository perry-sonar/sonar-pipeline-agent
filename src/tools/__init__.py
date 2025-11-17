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
from .scanner_selection import select_scanner
from .scanner_validation import validate_scanner_choice
from .project_key_generation import generate_project_key
from .expert_knowledge import (
    search_documentation,
    get_best_practices,
    troubleshoot_error,
)
from .sonarqube_project import ensure_project_exists
from .workflow_generator import generate_workflow
from .yaml_validation import validate_workflow_yaml
from .branch_management import generate_branch_name, ensure_branch_exists
from .file_management import create_workflow_file, workflow_file_exists
from .secret_management import ensure_secret_exists
from .pr_management import (
    create_or_update_pr,
    generate_pr_title,
    generate_pr_description,
)
from .dry_run import preview_execution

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
    "select_scanner",
    "validate_scanner_choice",
    "generate_project_key",
    "search_documentation",
    "get_best_practices",
    "troubleshoot_error",
    "ensure_project_exists",
    "generate_workflow",
    "validate_workflow_yaml",
    "generate_branch_name",
    "ensure_branch_exists",
    "create_workflow_file",
    "workflow_file_exists",
    "ensure_secret_exists",
    "create_or_update_pr",
    "generate_pr_title",
    "generate_pr_description",
    "preview_execution",
]

