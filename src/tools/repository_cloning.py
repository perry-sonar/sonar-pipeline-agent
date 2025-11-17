"""Repository cloning utilities."""

import asyncio
import shutil
from pathlib import Path
from subprocess import PIPE, Popen
from urllib.parse import urlparse, urlunparse


def _add_token_to_url(url: str, token: str | None) -> str:
    """Add GitHub token to URL for authentication."""
    if not token:
        return url

    parsed = urlparse(url)
    if "github.com" in parsed.netloc:
        if "@" in parsed.netloc:
            netloc = parsed.netloc.replace("@", f"{token}@", 1)
        else:
            netloc = f"{token}@github.com"
        new_parsed = parsed._replace(netloc=netloc)
        return urlunparse(new_parsed)

    return url


async def clone_repository(
    url: str,
    target_path: Path,
    shallow: bool = True,
    branch: str | None = None,
    github_token: str | None = None,
) -> Path:
    """Clone repository to target path."""
    target_path.mkdir(parents=True, exist_ok=True)

    authenticated_url = _add_token_to_url(url, github_token)

    cmd = ["git", "clone"]
    if shallow:
        cmd.extend(["--depth", "1"])
    if branch:
        cmd.extend(["--branch", branch])
    cmd.extend([authenticated_url, str(target_path)])

    process = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=PIPE,
        stderr=PIPE,
    )
    stdout, stderr = await process.communicate()

    if process.returncode != 0:
        error_msg = stderr.decode() if stderr else "Unknown error"
        raise RuntimeError(f"Failed to clone repository: {error_msg}")

    return target_path


def cleanup_repository(path: Path) -> None:
    """Remove cloned repository directory."""
    if path.exists() and path.is_dir():
        shutil.rmtree(path)

