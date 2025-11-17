"""Pull request management utilities."""

from ..clients.github import (
    create_pull_request,
    get_existing_pr,
    get_default_branch,
    update_pull_request,
)
from ..models.repository import RepositoryContext
from ..models.strategy import SonarQubeStrategy


def generate_pr_title(
    context: RepositoryContext,
    strategy: SonarQubeStrategy,
) -> str:
    """Generate PR title."""
    return "Add SonarQube integration"


def generate_pr_description(
    context: RepositoryContext,
    strategy: SonarQubeStrategy,
) -> str:
    """Generate PR description."""
    scanner_names = {
        "dotnet-sonarscanner": ".NET SonarScanner",
        "maven-sonarscanner": "Maven SonarScanner",
        "sonarqube-scan-action": "SonarQube Scan Action",
        "sonar-scanner-cli": "SonarQube Scanner CLI",
    }

    scanner_name = scanner_names.get(strategy.scanner_type, strategy.scanner_type)

    description = f"""## SonarQube Integration

This PR adds SonarQube code quality analysis to this repository.

### What's Added

- **Workflow File**: `.github/workflows/sonarcloud.yml`
- **Scanner**: {scanner_name}
- **Project Key**: `{strategy.project_key}`
- **Organization**: `{strategy.organization_key}`

### Configuration

- **Quality Gate**: {'Enabled' if strategy.workflow_structure.quality_gate else 'Disabled'}
- **Coverage Reporting**: {'Enabled' if strategy.workflow_structure.coverage_reporting else 'Disabled'}
- **Caching**: {'Enabled' if strategy.workflow_structure.caching else 'Disabled'}

### Next Steps

1. Ensure the `SONAR_TOKEN` secret is configured in repository settings
2. Merge this PR to enable SonarQube analysis
3. The workflow will run on pushes and pull requests

### Scanner Details

- **Type**: {strategy.scanner_type}
- **Confidence Score**: {strategy.confidence_score:.2f}
"""

    if strategy.risks:
        description += "\n### Risks Identified\n\n"
        for risk in strategy.risks:
            description += f"- {risk}\n"

    if strategy.expert_consultations:
        description += "\n### Expert Recommendations\n\n"
        for consultation in strategy.expert_consultations:
            description += f"- {consultation.answer}\n"

    return description


async def create_or_update_pr(
    token: str,
    repo: str,
    branch: str,
    title: str,
    description: str,
    update_existing: bool = False,
) -> str | None:
    """Create or update pull request."""
    base_branch = await get_default_branch(token, repo)

    existing_pr = await get_existing_pr(token, repo, branch, base_branch)

    if existing_pr and update_existing:
        pr_number = existing_pr["number"]
        await update_pull_request(token, pr_number, repo, title, description)
        return existing_pr.get("html_url")

    if existing_pr:
        return existing_pr.get("html_url")

    return await create_pull_request(token, repo, title, description, branch, base_branch)

