"""Workflow generator for SonarQube integration."""

from ..models.repository import RepositoryContext
from ..models.strategy import SonarQubeStrategy
from .workflow_templates import (
    generate_cli_workflow,
    generate_dotnet_workflow,
    generate_maven_workflow,
    generate_nodejs_workflow,
)


def generate_workflow(
    strategy: SonarQubeStrategy,
    context: RepositoryContext,
) -> str:
    """Generate GitHub Actions workflow YAML for SonarQube integration."""
    scanner_type = strategy.scanner_type

    if scanner_type == "dotnet-sonarscanner":
        return generate_dotnet_workflow(strategy, context)

    if scanner_type == "maven-sonarscanner":
        return generate_maven_workflow(strategy, context)

    if scanner_type == "sonarqube-scan-action":
        return generate_nodejs_workflow(strategy, context)

    if scanner_type == "sonar-scanner-cli":
        return generate_cli_workflow(strategy, context)

    raise ValueError(f"Unknown scanner type: {scanner_type}")

