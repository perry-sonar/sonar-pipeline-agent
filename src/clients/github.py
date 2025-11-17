from typing import Any
from .base import create_http_client, make_request


def _get_logger():
    """Lazy import to avoid circular dependency."""
    from ..utils.logging_config import get_logger
    return get_logger(__name__)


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
    logger = _get_logger()
    logger.debug(f"Creating branch {branch_name} in {repo} from {base_branch}")
    client = create_http_client("https://api.github.com", token)
    try:
        base_ref_response = await make_request(
            client,
            "GET",
            f"/repos/{repo}/git/ref/heads/{base_branch}",
        )
        if base_ref_response.status_code != 200:
            logger.error(f"Failed to get base branch {base_branch}: status {base_ref_response.status_code}")
            return False

        base_sha = base_ref_response.json()["object"]["sha"]
        logger.debug(f"Base branch SHA: {base_sha}")

        create_response = await make_request(
            client,
            "POST",
            f"/repos/{repo}/git/refs",
            json={"ref": f"refs/heads/{branch_name}", "sha": base_sha},
        )
        success = create_response.status_code == 201
        if success:
            logger.info(f"Branch {branch_name} created successfully")
        else:
            logger.error(f"Failed to create branch: status {create_response.status_code}")
        return success
    except Exception as e:
        logger.exception(f"Exception creating branch: {e}")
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
    logger = _get_logger()
    logger.debug(f"Creating/updating file {path} in {repo} on branch {branch}")
    client = create_http_client("https://api.github.com", token)
    try:
        import base64

        encoded_content = base64.b64encode(content.encode("utf-8")).decode("utf-8")

        existing_file = None
        if await file_exists(token, repo, path, branch):
            logger.debug(f"File {path} already exists, will update")
            file_response = await make_request(
                client,
                "GET",
                f"/repos/{repo}/contents/{path}",
                params={"ref": branch},
            )
            if file_response.status_code == 200:
                existing_file = file_response.json()
        else:
            logger.debug(f"File {path} does not exist, will create")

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
        success = response.status_code in (200, 201)
        if success:
            logger.info(f"File {path} {'updated' if existing_file else 'created'} successfully")
        else:
            logger.error(f"Failed to create/update file: status {response.status_code}")
        return success
    except Exception as e:
        logger.exception(f"Exception creating/updating file: {e}")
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
    logger = _get_logger()
    logger.info(f"Creating pull request: {title} ({head} -> {base})")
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
            pr_url = pr_data.get("html_url")
            logger.info(f"Pull request created: {pr_url}")
            return pr_url
        logger.error(f"Failed to create pull request: status {response.status_code}")
        return None
    except Exception as e:
        logger.exception(f"Exception creating pull request: {e}")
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


async def get_workflow_runs(
    token: str,
    repo: str,
    branch: str | None = None,
    per_page: int = 10,
) -> list[dict[str, Any]]:
    """Get workflow runs for a repository."""
    client = create_http_client("https://api.github.com", token)
    try:
        params: dict[str, Any] = {"per_page": per_page}
        if branch:
            params["branch"] = branch
        response = await make_request(
            client,
            "GET",
            f"/repos/{repo}/actions/runs",
            params=params,
        )
        if response.status_code == 200:
            data = response.json()
            return data.get("workflow_runs", [])
        return []
    except Exception:
        return []
    finally:
        await client.aclose()


async def get_workflow_run(
    token: str,
    repo: str,
    run_id: int,
) -> dict[str, Any] | None:
    """Get specific workflow run."""
    client = create_http_client("https://api.github.com", token)
    try:
        response = await make_request(
            client,
            "GET",
            f"/repos/{repo}/actions/runs/{run_id}",
        )
        if response.status_code == 200:
            return response.json()
        return None
    except Exception:
        return None
    finally:
        await client.aclose()


async def get_job_logs(
    token: str,
    repo: str,
    job_id: int,
) -> str | None:
    """Get logs for a specific job."""
    client = create_http_client("https://api.github.com", token)
    try:
        response = await make_request(
            client,
            "GET",
            f"/repos/{repo}/actions/jobs/{job_id}/logs",
        )
        if response.status_code == 200:
            return response.text
        return None
    except Exception:
        return None
    finally:
        await client.aclose()


async def get_workflow_jobs(
    token: str,
    repo: str,
    run_id: int,
) -> list[dict[str, Any]]:
    """Get jobs for a workflow run."""
    client = create_http_client("https://api.github.com", token)
    try:
        response = await make_request(
            client,
            "GET",
            f"/repos/{repo}/actions/runs/{run_id}/jobs",
        )
        if response.status_code == 200:
            data = response.json()
            return data.get("jobs", [])
        return []
    except Exception:
        return []
    finally:
        await client.aclose()


async def wait_for_workflow_completion(
    token: str,
    repo: str,
    run_id: int,
    timeout: int = 600,
    check_interval: int = 10,
) -> str:
    """Wait for workflow completion with timeout."""
    import asyncio
    elapsed = 0

    while elapsed < timeout:
        run = await get_workflow_run(token, repo, run_id)
        if not run:
            return "unknown"

        status = run.get("status", "unknown")
        conclusion = run.get("conclusion")

        if status == "completed":
            return conclusion or "unknown"

        await asyncio.sleep(check_interval)
        elapsed += check_interval

    return "timeout"


async def get_file_sha(
    token: str,
    repo: str,
    path: str,
    branch: str,
) -> str | None:
    """Get file SHA for updating file."""
    client = create_http_client("https://api.github.com", token)
    try:
        response = await make_request(
            client,
            "GET",
            f"/repos/{repo}/contents/{path}",
            params={"ref": branch},
        )
        if response.status_code == 200:
            return response.json().get("sha")
        return None
    except Exception:
        return None
    finally:
        await client.aclose()


async def update_file(
    token: str,
    repo: str,
    path: str,
    content: str,
    branch: str,
    message: str,
    sha: str,
) -> bool:
    """Update file in repository."""
    client = create_http_client("https://api.github.com", token)
    try:
        import base64

        encoded_content = base64.b64encode(content.encode("utf-8")).decode("utf-8")

        response = await make_request(
            client,
            "PUT",
            f"/repos/{repo}/contents/{path}",
            json={
                "message": message,
                "content": encoded_content,
                "branch": branch,
                "sha": sha,
            },
        )
        return response.status_code in (200, 201)
    except Exception:
        return False
    finally:
        await client.aclose()
