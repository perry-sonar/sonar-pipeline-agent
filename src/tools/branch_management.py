"""Branch management utilities."""

from datetime import datetime

from ..clients.github import branch_exists, create_branch, get_default_branch


def generate_branch_name(repo_name: str) -> str:
    """Generate branch name for SonarQube integration."""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"sonarqube-integration-{timestamp}"


async def ensure_branch_exists(
    token: str,
    repo: str,
    branch_name: str,
) -> bool:
    """Ensure branch exists, create if it doesn't."""
    if await branch_exists(token, repo, branch_name):
        return True

    default_branch = await get_default_branch(token, repo)
    return await create_branch(token, repo, branch_name, default_branch)

