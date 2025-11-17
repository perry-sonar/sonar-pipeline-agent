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


async def get_user(token: str) -> dict:
    """Get authenticated user information."""
    client = create_http_client("https://api.github.com", token)
    try:
        response = await make_request(client, "GET", "/user")
        return response.json()
    finally:
        await client.aclose()
