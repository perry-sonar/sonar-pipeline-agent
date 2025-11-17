"""SonarQube project management utilities."""

from ..clients.sonarqube import (
    create_project,
    project_exists,
    bind_project_to_repo,
)
from ..models.config import AgentConfig
from ..models.repository import RepositoryContext
from ..models.strategy import SonarQubeStrategy


async def ensure_project_exists(
    strategy: SonarQubeStrategy, repo_context: RepositoryContext, config: AgentConfig
) -> bool:
    """Ensure SonarQube project exists, create if needed."""
    if not config.sonar_url:
        return False

    url = config.sonar_url
    token = config.sonar_token

    exists = await project_exists(url, token, strategy.project_key)
    if exists:
        return True

    created = await create_project(
        url, token, strategy.project_key, repo_context.name, strategy.organization_key
    )
    if not created:
        return False

    bound = await bind_project_to_repo(url, token, strategy.project_key, repo_context.url)
    return bound

