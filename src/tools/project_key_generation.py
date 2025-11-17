"""Project key generation utilities."""

import re


def generate_project_key(repo_name: str, org_key: str, structure: str = "single-module") -> str:
    """Generate SonarQube project key."""
    normalized_repo = re.sub(r"[^a-zA-Z0-9_-]", "_", repo_name)
    normalized_repo = re.sub(r"_+", "_", normalized_repo).strip("_")

    if structure == "monorepo":
        return f"{org_key}_{normalized_repo}_monorepo"

    if structure == "multi-module":
        return f"{org_key}_{normalized_repo}_multimodule"

    return f"{org_key}_{normalized_repo}"

