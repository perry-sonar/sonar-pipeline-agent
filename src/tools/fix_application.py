"""Fix application tools."""

from ..models.config import AgentConfig
from ..models.result import WorkflowFix
from ..clients.github import get_file_sha, update_file


async def apply_fix_to_repository(
    config: AgentConfig,
    repo: str,
    branch: str,
    fix: WorkflowFix,
    workflow_path: str = ".github/workflows/sonarcloud.yml",
) -> bool:
    """Apply fix to repository."""
    if not fix.new_workflow_content:
        return False

    sha = await get_file_sha(config.github_token, repo, workflow_path, branch)
    if not sha:
        return False

    return await update_file(
        config.github_token,
        repo,
        workflow_path,
        fix.new_workflow_content,
        branch,
        f"Fix: {fix.description}",
        sha,
    )

