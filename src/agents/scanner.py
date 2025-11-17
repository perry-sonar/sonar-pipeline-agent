"""Scanner Agent for repository analysis."""

from pathlib import Path

from ..models.config import AgentConfig
from ..models.repository import RepositoryContext, RepositoryInfo
from ..tools import (
    analyze_ci_files,
    clone_repository,
    detect_build_systems,
    detect_coverage_tools,
    detect_languages,
    detect_test_frameworks,
    detect_project_structure,
    extract_dependencies,
)


async def analyze_repository(
    repo_info: RepositoryInfo,
    clone_path: Path,
    temp_dir: Path,
    config: AgentConfig | None = None,
) -> RepositoryContext:
    """Analyze repository and create comprehensive RepositoryContext."""
    cloned_path = await clone_repository(
        repo_info.url,
        clone_path,
        shallow=True,
        branch=repo_info.default_branch,
        github_token=config.github_token if config else None,
    )

    try:
        languages = detect_languages(cloned_path)
        build_systems = detect_build_systems(cloned_path, languages)
        test_frameworks = detect_test_frameworks(cloned_path, languages)
        coverage_tools = detect_coverage_tools(cloned_path, languages)
        ci_files = analyze_ci_files(cloned_path)
        project_structure = detect_project_structure(cloned_path)
        dependencies = extract_dependencies(cloned_path, build_systems)

        return RepositoryContext(
            name=repo_info.name,
            full_name=repo_info.full_name,
            url=repo_info.url,
            languages=languages,
            build_systems=build_systems,
            test_frameworks=test_frameworks,
            coverage_tools=coverage_tools,
            project_structure=project_structure,
            ci_provider=repo_info.ci_provider,
            existing_ci_files=ci_files,
            dependencies=dependencies,
        )
    finally:
        from ..tools.repository_cloning import cleanup_repository

        if cloned_path.exists():
            cleanup_repository(cloned_path)

