from typing import Any
from .base import create_http_client, make_request


async def verify_token(token: str) -> bool:
    """Verify GitHub token authentication."""
    client = create_http_client("https://api.github.com", token)
    try:
        response = await make_request(client, "GET", "/user")
        return response.status_code == 200
    except Exception:
        return False
    finally:
        await client.aclose()


async def get_user(token: str) -> dict[str, Any]:
    """Get authenticated user information."""
    client = create_http_client("https://api.github.com", token)
    try:
        response = await make_request(client, "GET", "/user")
        return response.json()
    finally:
        await client.aclose()


async def list_organization_repos(
    token: str,
    org: str,
    per_page: int = 100,
) -> list[dict[str, Any]]:
    """List repositories from a GitHub organization."""
    client = create_http_client("https://api.github.com", token)
    repos: list[dict[str, Any]] = []
    page = 1

    try:
        while True:
            response = await make_request(
                client,
                "GET",
                f"/orgs/{org}/repos",
                params={"per_page": per_page, "page": page, "type": "all"},
            )
            page_repos = response.json()
            if not page_repos:
                break
            repos.extend(page_repos)
            if len(page_repos) < per_page:
                break
            page += 1
    finally:
        await client.aclose()

    return repos


async def list_user_repos(
    token: str,
    username: str,
    per_page: int = 100,
) -> list[dict[str, Any]]:
    """List repositories from a GitHub user."""
    client = create_http_client("https://api.github.com", token)
    repos: list[dict[str, Any]] = []
    page = 1

    try:
        while True:
            response = await make_request(
                client,
                "GET",
                f"/users/{username}/repos",
                params={"per_page": per_page, "page": page, "type": "all"},
            )
            page_repos = response.json()
            if not page_repos:
                break
            repos.extend(page_repos)
            if len(page_repos) < per_page:
                break
            page += 1
    finally:
        await client.aclose()

    return repos


async def get_repository(token: str, full_name: str) -> dict[str, Any]:
    """Get repository information by full name."""
    client = create_http_client("https://api.github.com", token)
    try:
        response = await make_request(client, "GET", f"/repos/{full_name}")
        return response.json()
    finally:
        await client.aclose()


async def get_repository_contents(
    token: str,
    full_name: str,
    path: str = "",
) -> list[dict[str, Any]]:
    """Get repository contents at a specific path."""
    client = create_http_client("https://api.github.com", token)
    try:
        response = await make_request(
            client,
            "GET",
            f"/repos/{full_name}/contents/{path}",
        )
        contents = response.json()
        return contents if isinstance(contents, list) else [contents]
    finally:
        await client.aclose()
