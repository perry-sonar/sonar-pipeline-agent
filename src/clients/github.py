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


async def get_default_branch(token: str, repo: str) -> str:
    """Get default branch name for repository."""
    repo_data = await get_repository(token, repo)
    return repo_data.get("default_branch", "main")


async def branch_exists(token: str, repo: str, branch_name: str) -> bool:
    """Check if branch exists in repository."""
    client = create_http_client("https://api.github.com", token)
    try:
        response = await make_request(
            client,
            "GET",
            f"/repos/{repo}/branches/{branch_name}",
        )
        return response.status_code == 200
    except Exception:
        return False
    finally:
        await client.aclose()


async def create_branch(
    token: str,
    repo: str,
    branch_name: str,
    base_branch: str = "main",
) -> bool:
    """Create a new branch from base branch."""
    client = create_http_client("https://api.github.com", token)
    try:
        base_ref_response = await make_request(
            client,
            "GET",
            f"/repos/{repo}/git/ref/heads/{base_branch}",
        )
        if base_ref_response.status_code != 200:
            return False

        base_sha = base_ref_response.json()["object"]["sha"]

        create_response = await make_request(
            client,
            "POST",
            f"/repos/{repo}/git/refs",
            json={"ref": f"refs/heads/{branch_name}", "sha": base_sha},
        )
        return create_response.status_code == 201
    except Exception:
        return False
    finally:
        await client.aclose()


async def file_exists(token: str, repo: str, path: str, branch: str) -> bool:
    """Check if file exists in repository."""
    client = create_http_client("https://api.github.com", token)
    try:
        response = await make_request(
            client,
            "GET",
            f"/repos/{repo}/contents/{path}",
            params={"ref": branch},
        )
        return response.status_code == 200
    except Exception:
        return False
    finally:
        await client.aclose()


async def get_file_content(
    token: str,
    repo: str,
    path: str,
    branch: str,
) -> str | None:
    """Get file content from repository."""
    client = create_http_client("https://api.github.com", token)
    try:
        response = await make_request(
            client,
            "GET",
            f"/repos/{repo}/contents/{path}",
            params={"ref": branch},
        )
        if response.status_code == 200:
            import base64

            content_data = response.json()
            if content_data.get("encoding") == "base64":
                return base64.b64decode(content_data["content"]).decode("utf-8")
            return content_data.get("content", "")
        return None
    except Exception:
        return None
    finally:
        await client.aclose()


async def create_file(
    token: str,
    repo: str,
    path: str,
    content: str,
    branch: str,
    message: str,
) -> bool:
    """Create or update file in repository."""
    client = create_http_client("https://api.github.com", token)
    try:
        import base64

        encoded_content = base64.b64encode(content.encode("utf-8")).decode("utf-8")

        existing_file = None
        if await file_exists(token, repo, path, branch):
            file_response = await make_request(
                client,
                "GET",
                f"/repos/{repo}/contents/{path}",
                params={"ref": branch},
            )
            if file_response.status_code == 200:
                existing_file = file_response.json()

        payload: dict[str, Any] = {
            "message": message,
            "content": encoded_content,
            "branch": branch,
        }

        if existing_file:
            payload["sha"] = existing_file["sha"]

        response = await make_request(
            client,
            "PUT",
            f"/repos/{repo}/contents/{path}",
            json=payload,
        )
        return response.status_code in (200, 201)
    except Exception:
        return False
    finally:
        await client.aclose()


async def create_secret(
    token: str,
    repo: str,
    secret_name: str,
    secret_value: str,
) -> bool:
    """Create or update repository secret using GitHub API."""
    from nacl import encoding, public

    client = create_http_client("https://api.github.com", token)
    try:
        public_key_response = await make_request(
            client,
            "GET",
            f"/repos/{repo}/actions/secrets/public-key",
        )
        if public_key_response.status_code != 200:
            return False

        key_data = public_key_response.json()
        public_key = public.PublicKey(
            key_data["key"].encode("utf-8"), encoding.Base64Encoder()
        )
        sealed_box = public.SealedBox(public_key)
        encrypted_value = sealed_box.encrypt(secret_value.encode("utf-8"))

        import base64

        encrypted_secret = base64.b64encode(encrypted_value).decode("utf-8")

        response = await make_request(
            client,
            "PUT",
            f"/repos/{repo}/actions/secrets/{secret_name}",
            json={
                "encrypted_value": encrypted_secret,
                "key_id": key_data["key_id"],
            },
        )
        return response.status_code in (200, 201, 204)
    except Exception:
        return False
    finally:
        await client.aclose()


async def secret_exists(token: str, repo: str, secret_name: str) -> bool:
    """Check if secret exists in repository."""
    client = create_http_client("https://api.github.com", token)
    try:
        response = await make_request(
            client,
            "GET",
            f"/repos/{repo}/actions/secrets/{secret_name}",
        )
        return response.status_code == 200
    except Exception:
        return False
    finally:
        await client.aclose()


async def get_existing_pr(
    token: str,
    repo: str,
    head: str,
    base: str,
) -> dict[str, Any] | None:
    """Get existing pull request for head branch."""
    client = create_http_client("https://api.github.com", token)
    try:
        response = await make_request(
            client,
            "GET",
            f"/repos/{repo}/pulls",
            params={"head": f"{repo.split('/')[0]}:{head}", "base": base, "state": "open"},
        )
        if response.status_code == 200:
            prs = response.json()
            return prs[0] if prs else None
        return None
    except Exception:
        return None
    finally:
        await client.aclose()


async def create_pull_request(
    token: str,
    repo: str,
    title: str,
    body: str,
    head: str,
    base: str,
) -> str | None:
    """Create pull request."""
    client = create_http_client("https://api.github.com", token)
    try:
        response = await make_request(
            client,
            "POST",
            f"/repos/{repo}/pulls",
            json={
                "title": title,
                "body": body,
                "head": head,
                "base": base,
            },
        )
        if response.status_code == 201:
            pr_data = response.json()
            return pr_data.get("html_url")
        return None
    except Exception:
        return None
    finally:
        await client.aclose()


async def update_pull_request(
    token: str,
    pr_number: int,
    repo: str,
    title: str,
    body: str,
) -> bool:
    """Update existing pull request."""
    client = create_http_client("https://api.github.com", token)
    try:
        response = await make_request(
            client,
            "PATCH",
            f"/repos/{repo}/pulls/{pr_number}",
            json={"title": title, "body": body},
        )
        return response.status_code == 200
    except Exception:
        return False
    finally:
        await client.aclose()
