"""File management utilities."""

from ..clients.github import create_file, file_exists


async def create_workflow_file(
    token: str,
    repo: str,
    workflow_content: str,
    branch: str,
) -> bool:
    """Create workflow file in repository."""
    workflow_path = ".github/workflows/sonarcloud.yml"
    commit_message = "Add SonarQube integration workflow"

    return await create_file(
        token,
        repo,
        workflow_path,
        workflow_content,
        branch,
        commit_message,
    )


async def workflow_file_exists(
    token: str,
    repo: str,
    branch: str,
) -> bool:
    """Check if workflow file exists."""
    workflow_path = ".github/workflows/sonarcloud.yml"
    return await file_exists(token, repo, workflow_path, branch)

