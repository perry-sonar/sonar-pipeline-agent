"""Dry-run utilities for execution preview."""

from ..models.repository import RepositoryContext
from ..models.result import ExecutionPreview
from ..models.strategy import SonarQubeStrategy
from .branch_management import generate_branch_name
from .pr_management import generate_pr_description, generate_pr_title
from .workflow_generator import generate_workflow


def preview_execution(
    strategy: SonarQubeStrategy,
    context: RepositoryContext,
) -> ExecutionPreview:
    """Generate execution preview without creating files."""
    workflow_content = generate_workflow(strategy, context)
    branch_name = generate_branch_name(context.name)
    pr_title = generate_pr_title(context, strategy)
    pr_description = generate_pr_description(context, strategy)
    secrets_to_create = ["SONAR_TOKEN"]

    return ExecutionPreview(
        workflow_content=workflow_content,
        branch_name=branch_name,
        pr_title=pr_title,
        pr_description=pr_description,
        secrets_to_create=secrets_to_create,
    )

