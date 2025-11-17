"""Scanner Agent for repository analysis."""

from pathlib import Path

from ..models.config import AgentConfig
from ..models.repository import RepositoryContext, RepositoryInfo
from ..utils.logging_config import get_logger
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

logger = get_logger(__name__)


async def analyze_repository(
    repo_info: RepositoryInfo,
    clone_path: Path,
    temp_dir: Path,
    config: AgentConfig | None = None,
) -> RepositoryContext:
    """Analyze repository and create comprehensive RepositoryContext."""
    logger.info(f"Starting repository analysis: {repo_info.full_name}")
    logger.debug(f"Clone path: {clone_path}, Branch: {repo_info.default_branch}")
    
    cloned_path = await clone_repository(
        repo_info.url,
        clone_path,
        shallow=True,
        branch=repo_info.default_branch,
        github_token=config.github_token if config else None,
    )
    logger.info(f"Repository cloned successfully: {cloned_path}")

    try:
        logger.debug("Detecting languages")
        languages = detect_languages(cloned_path)
        logger.debug(f"Detected languages: {languages}")
        
        logger.debug("Detecting build systems")
        build_systems = detect_build_systems(cloned_path, languages)
        logger.debug(f"Detected build systems: {build_systems}")
        
        logger.debug("Detecting test frameworks")
        test_frameworks = detect_test_frameworks(cloned_path, languages)
        logger.debug(f"Detected test frameworks: {test_frameworks}")
        
        logger.debug("Detecting coverage tools")
        coverage_tools = detect_coverage_tools(cloned_path, languages)
        logger.debug(f"Detected coverage tools: {coverage_tools}")
        
        logger.debug("Analyzing CI files")
        ci_files = analyze_ci_files(cloned_path)
        logger.debug(f"Found CI files: {ci_files}")
        
        logger.debug("Detecting project structure")
        project_structure = detect_project_structure(cloned_path)
        logger.debug(f"Project structure: {project_structure}")
        
        logger.debug("Extracting dependencies")
        dependencies = extract_dependencies(cloned_path, build_systems)
        logger.debug(f"Found {len(dependencies)} dependencies")

        context = RepositoryContext(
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
        logger.info(f"Repository analysis completed: {context.full_name}")
        return context
    finally:
        from ..tools.repository_cloning import cleanup_repository

        if cloned_path.exists():
            logger.debug(f"Cleaning up cloned repository: {cloned_path}")
            cleanup_repository(cloned_path)

