"""Workflow generator for SonarQube integration."""

from typing import Optional

from ..models.repository import RepositoryContext
from ..models.strategy import SonarQubeStrategy
from .workflow_templates import (
    generate_cli_workflow,
    generate_dotnet_workflow,
    generate_maven_workflow,
    generate_nodejs_workflow,
)
from .template_reuse import get_template_for_context
from ..learning import TemplateStorage


def generate_workflow(
    strategy: SonarQubeStrategy,
    context: RepositoryContext,
    use_templates: bool = True,
    template_storage: Optional[TemplateStorage] = None,
) -> str:
    """Generate GitHub Actions workflow YAML for SonarQube integration."""
    if use_templates:
        template_content = get_template_for_context(
            context, strategy, template_storage, use_templates=True
        )
        if template_content:
            return template_content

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

