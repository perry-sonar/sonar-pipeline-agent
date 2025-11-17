from .base import create_http_client, make_request
import httpx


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
