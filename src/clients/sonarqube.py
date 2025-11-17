from .base import create_http_client, make_request
import httpx


def _get_logger():
    """Lazy import to avoid circular dependency."""
    from ..utils.logging_config import get_logger
    return get_logger(__name__)


async def verify_connectivity(url: str, token: str) -> bool:
    """Verify SonarQube connectivity."""
    client = create_http_client(url, token)
    try:
        response = await make_request(client, "GET", "/api/system/status")
        return response.status_code == 200
    except Exception:
        return False
    finally:
        await client.aclose()


async def verify_token(url: str, token: str) -> bool:
    """Verify SonarQube token authentication."""
    client = create_http_client(url, token)
    try:
        response = await make_request(client, "GET", "/api/authentication/validate")
        data = response.json()
        return data.get("valid", False)
    except Exception:
        return False
    finally:
        await client.aclose()


async def verify_organization_access(url: str, token: str, org_key: str) -> bool:
    """Verify access to organization."""
    client = create_http_client(url, token)
    try:
        response = await make_request(
            client,
            "GET",
            "/api/organizations/search",
            params={"organizations": org_key},
        )
        data = response.json()
        orgs = data.get("organizations", [])
        return any(org.get("key") == org_key for org in orgs)
    except httpx.HTTPStatusError as e:
        if e.response.status_code in (404, 403):
            return False
        raise
    except Exception:
        return False
    finally:
        await client.aclose()


async def project_exists(url: str, token: str, project_key: str) -> bool:
    """Check if SonarQube project exists."""
    client = create_http_client(url, token)
    try:
        response = await make_request(
            client,
            "GET",
            "/api/projects/search",
            params={"projects": project_key},
        )
        data = response.json()
        projects = data.get("components", [])
        return any(proj.get("key") == project_key for proj in projects)
    except httpx.HTTPStatusError as e:
        if e.response.status_code in (404, 403):
            return False
        raise
    except Exception:
        return False
    finally:
        await client.aclose()


async def create_project(
    url: str, token: str, project_key: str, name: str, organization: str
) -> bool:
    """Create SonarQube project."""
    logger = _get_logger()
    logger.info(f"Creating SonarQube project: {project_key} ({name}) in organization {organization}")
    client = create_http_client(url, token)
    try:
        response = await make_request(
            client,
            "POST",
            "/api/projects/create",
            params={
                "project": project_key,
                "name": name,
                "organization": organization,
            },
        )
        success = response.status_code in (200, 201)
        if success:
            logger.info(f"Project {project_key} created successfully")
        else:
            logger.warning(f"Project creation returned status {response.status_code}")
        return success
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 400:
            data = e.response.json()
            if "already exists" in str(data).lower():
                logger.info(f"Project {project_key} already exists")
                return True
        logger.error(f"HTTP error creating project: {e.response.status_code}")
        return False
    except Exception as e:
        logger.exception(f"Exception creating project: {e}")
        return False
    finally:
        await client.aclose()


async def bind_project_to_repo(
    url: str, token: str, project_key: str, repo_url: str
) -> bool:
    """Bind SonarQube project to repository URL."""
    client = create_http_client(url, token)
    try:
        response = await make_request(
            client,
            "POST",
            "/api/project_links/create",
            params={"projectKey": project_key, "name": "Repository", "url": repo_url},
        )
        return response.status_code in (200, 201)
    except httpx.HTTPStatusError:
        return False
    except Exception:
        return False
    finally:
        await client.aclose()
