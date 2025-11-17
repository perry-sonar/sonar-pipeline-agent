from pydantic import BaseModel, Field
from typing import Literal


class PreflightResult(BaseModel):
    """Preflight check result."""

    check_name: str = Field(..., description="Name of the check")
    success: bool = Field(..., description="Whether the check passed")
    message: str = Field(..., description="Human-readable message")
    error: str | None = Field(default=None, description="Error message if check failed")


class IntegrationResult(BaseModel):
    """Result of integration attempt."""

    repository: str = Field(..., description="Repository name")
    success: bool = Field(..., description="Whether integration succeeded")
    errors: list[str] = Field(default_factory=list, description="List of errors")
    pr_url: str | None = Field(default=None, description="Pull request URL if created")


class ExecutionResult(BaseModel):
    """Result of execution attempt."""

    success: bool = Field(..., description="Whether execution succeeded")
    pr_url: str | None = Field(default=None, description="Pull request URL if created")
    branch_name: str | None = Field(default=None, description="Branch name if created")
    workflow_path: str | None = Field(default=None, description="Workflow file path")
    errors: list[str] = Field(default_factory=list, description="List of errors")


class ExecutionPreview(BaseModel):
    """Preview of execution without creating files."""

    workflow_content: str = Field(..., description="Generated workflow content")
    branch_name: str = Field(..., description="Proposed branch name")
    pr_title: str = Field(..., description="Proposed PR title")
    pr_description: str = Field(..., description="Proposed PR description")
    secrets_to_create: list[str] = Field(
        default_factory=list, description="Secrets that would be created"
    )

