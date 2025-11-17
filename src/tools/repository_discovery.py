"""Repository discovery and filtering tools."""

from pathlib import Path
from typing import Any

from ..clients.github import (
    get_repository_contents,
    list_organization_repos,
    list_user_repos,
)
from ..models.config import AgentConfig
from ..models.repository import RepositoryInfo


async def discover_repositories(
    config: AgentConfig,
    organization: str | None = None,
    username: str | None = None,
) -> list[RepositoryInfo]:
    """Discover repositories from GitHub organization or user."""
    repos_data: list[dict[str, Any]] = []

    if organization:
        repos_data = await list_organization_repos(config.github_token, organization)
    elif username:
        repos_data = await list_user_repos(config.github_token, username)
    else:
        raise ValueError("Either organization or username must be provided")

    return [
        RepositoryInfo(
            name=repo["name"],
            full_name=repo["full_name"],
            url=repo["html_url"],
            default_branch=repo.get("default_branch", "main"),
            ci_provider="github",
        )
        for repo in repos_data
    ]


async def detect_sonarqube_integration(
    config: AgentConfig,
    repo_info: RepositoryInfo,
) -> bool:
    """Detect if repository has existing SonarQube integration."""
    keywords = ["sonar", "sonarqube", "sonarcloud"]

    try:
        workflows = await get_repository_contents(
            config.github_token,
            repo_info.full_name,
            ".github/workflows",
        )

        for item in workflows:
            if item.get("type") == "file" and item.get("name", "").endswith((".yml", ".yaml")):
                content_response = await get_repository_contents(
                    config.github_token,
                    repo_info.full_name,
                    f".github/workflows/{item['name']}",
                )
                if isinstance(content_response, list) and content_response:
                    content_item = content_response[0]
                    if content_item.get("encoding") == "base64":
                        import base64

                        content = base64.b64decode(content_item["content"]).decode("utf-8")
                        if any(keyword in content.lower() for keyword in keywords):
                            return True
    except Exception:
        pass

    ci_files = [
        ".gitlab-ci.yml",
        "azure-pipelines.yml",
        "bitbucket-pipelines.yml",
    ]
    for ci_file in ci_files:
        try:
            contents = await get_repository_contents(
                config.github_token,
                repo_info.full_name,
                ci_file,
            )
            if contents:
                content_item = contents[0] if isinstance(contents, list) else contents
                if content_item.get("encoding") == "base64":
                    import base64

                    content = base64.b64decode(content_item["content"]).decode("utf-8")
                    if any(keyword in content.lower() for keyword in keywords):
                        return True
        except Exception:
            continue

    from ..clients.github import get_repository

    try:
        repo = await get_repository(config.github_token, repo_info.full_name)
        topics = repo.get("topics", [])
        description = (repo.get("description") or "").lower()

        for keyword in keywords:
            if any(keyword in topic.lower() for topic in topics):
                return True
            if keyword in description:
                return True
    except Exception:
        pass

    return False


async def filter_existing_integrations(
    config: AgentConfig,
    repos: list[RepositoryInfo],
) -> list[RepositoryInfo]:
    """Filter out repositories with existing SonarQube integration."""
    filtered: list[RepositoryInfo] = []

    for repo in repos:
        has_integration = await detect_sonarqube_integration(config, repo)
        if not has_integration:
            filtered.append(repo)

    return filtered

