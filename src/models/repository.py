from __future__ import annotations

from pydantic import BaseModel, Field
from typing import Literal, Any
from dataclasses import dataclass, field


class RepositoryInfo(BaseModel):
    """Information about a discovered repository."""

    name: str = Field(..., description="Repository name")
    full_name: str = Field(..., description="Full repository name (owner/repo)")
    url: str = Field(..., description="Repository URL")
    default_branch: str = Field(..., description="Default branch name")
    has_sonarqube: bool = Field(default=False, description="Whether repository has SonarQube integration")
    ci_provider: Literal["github", "gitlab", "azure-devops", "bitbucket"] = Field(
        default="github", description="CI/CD provider"
    )


class RepositoryContext(BaseModel):
    """Comprehensive repository analysis context."""

    name: str = Field(..., description="Repository name")
    full_name: str = Field(..., description="Full repository name (owner/repo)")
    url: str = Field(..., description="Repository URL")
    languages: list[str] = Field(default_factory=list, description="Programming languages detected")
    build_systems: list[str] = Field(default_factory=list, description="Build systems detected")
    test_frameworks: list[str] = Field(default_factory=list, description="Test frameworks detected")
    coverage_tools: list[str] = Field(default_factory=list, description="Code coverage tools detected")
    project_structure: Literal["monorepo", "multi-module", "single-module"] = Field(
        default="single-module", description="Project structure type"
    )
    ci_provider: Literal["github", "gitlab", "azure-devops", "bitbucket"] = Field(
        ..., description="CI/CD provider"
    )
    existing_ci_files: list[str] = Field(default_factory=list, description="Existing CI/CD configuration files")
    dependencies: dict[str, str] = Field(default_factory=dict, description="Key dependencies and versions")
    metadata: dict[str, Any] = Field(
        default_factory=dict, description="Additional repository metadata"
    )


@dataclass
class ExecutorState:
    """State for executor workflow."""

    strategy: "SonarQubeStrategy | None" = None
    repository_context: "RepositoryContext | None" = None
    workflow_content: str | None = None
    branch_name: str | None = None
    pr_url: str | None = None
    dry_run: bool = False
    update_existing: bool = False
    config: "AgentConfig | None" = None
    errors: list[str] = field(default_factory=list)


@dataclass
class RemediationState:
    """State for remediation workflow."""

    pr_url: str | None = None
    workflow_path: str = ".github/workflows/sonarcloud.yml"
    iteration_count: int = 0
    max_iterations: int = 5
    failure_history: list["FailureAnalysis"] = field(default_factory=list)
    current_fix: "WorkflowFix | None" = None
    applied_fixes: list["WorkflowFix"] = field(default_factory=list)
    repository_context: "RepositoryContext | None" = None
    strategy: "SonarQubeStrategy | None" = None
    config: "AgentConfig | None" = None
    errors: list[str] = field(default_factory=list)
    run_id: int | None = None
    branch_name: str | None = None

