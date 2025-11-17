"""CI/CD configuration analysis utilities."""

from pathlib import Path


def analyze_ci_files(repo_path: Path) -> list[str]:
    """Analyze existing CI/CD configuration files."""
    ci_files: list[str] = []

    github_workflows = repo_path / ".github" / "workflows"
    if github_workflows.exists():
        for workflow_file in github_workflows.glob("*.yml"):
            ci_files.append(str(workflow_file.relative_to(repo_path)))
        for workflow_file in github_workflows.glob("*.yaml"):
            ci_files.append(str(workflow_file.relative_to(repo_path)))

    gitlab_ci = repo_path / ".gitlab-ci.yml"
    if gitlab_ci.exists():
        ci_files.append(".gitlab-ci.yml")

    azure_pipelines = repo_path / "azure-pipelines.yml"
    if azure_pipelines.exists():
        ci_files.append("azure-pipelines.yml")

    bitbucket_pipelines = repo_path / "bitbucket-pipelines.yml"
    if bitbucket_pipelines.exists():
        ci_files.append("bitbucket-pipelines.yml")

    return sorted(ci_files)

