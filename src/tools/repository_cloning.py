"""Repository cloning utilities."""

import asyncio
import shutil
from pathlib import Path
from subprocess import PIPE, Popen


async def clone_repository(
    url: str,
    target_path: Path,
    shallow: bool = True,
    branch: str | None = None,
) -> Path:
    """Clone repository to target path."""
    target_path.mkdir(parents=True, exist_ok=True)

    cmd = ["git", "clone"]
    if shallow:
        cmd.extend(["--depth", "1"])
    if branch:
        cmd.extend(["--branch", branch])
    cmd.extend([url, str(target_path)])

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

