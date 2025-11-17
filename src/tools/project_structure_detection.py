"""Project structure detection utilities."""

from pathlib import Path
from typing import Literal


def detect_project_structure(repo_path: Path) -> Literal["monorepo", "multi-module", "single-module"]:
    """Detect project structure type."""
    pom_files = list(repo_path.rglob("pom.xml"))
    gradle_files = list(repo_path.rglob("build.gradle"))
    csproj_files = list(repo_path.rglob("*.csproj"))
    package_json_files = list(repo_path.rglob("package.json"))

    if len(pom_files) > 1 or len(gradle_files) > 1 or len(csproj_files) > 1:
        return "multi-module"

    if len(package_json_files) > 1:
        package_json = repo_path / "package.json"
        if package_json.exists():
            try:
                import json

                content = json.loads(package_json.read_text())
                if "workspaces" in content or "lerna" in str(content):
                    return "monorepo"
            except Exception:
                pass

        lerna_json = repo_path / "lerna.json"
        if lerna_json.exists():
            return "monorepo"

        if any(repo_path.rglob("pnpm-workspace.yaml")) or any(repo_path.rglob("yarn.lock")):
            return "monorepo"

    if len(pom_files) > 1 or len(gradle_files) > 1:
        return "multi-module"

    return "single-module"

