from pydantic import BaseModel, Field
from typing import Literal, Any
from enum import Enum
from datetime import datetime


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


class FailureType(str, Enum):
    """Failure type enumeration."""

    SECRET_MISSING = "secret_missing"
    CONFIG_ERROR = "config_error"
    SCANNER_ERROR = "scanner_error"
    AUTH_ERROR = "auth_error"
    NETWORK_ERROR = "network_error"
    UNKNOWN = "unknown"


class PipelineStatus(BaseModel):
    """Pipeline status model."""

    status: Literal["success", "failure", "in_progress", "cancelled"] = Field(
        ..., description="Pipeline status"
    )
    run_id: int | None = Field(default=None, description="Workflow run ID")
    failed_jobs: list[dict[str, Any]] = Field(
        default_factory=list, description="Failed jobs"
    )
    logs: str | None = Field(default=None, description="Job logs")


class FailureAnalysis(BaseModel):
    """Failure analysis model."""

    failure_type: FailureType = Field(..., description="Type of failure")
    error_message: str = Field(..., description="Error message")
    log_excerpt: str = Field(..., description="Relevant log excerpt")
    root_cause: str = Field(..., description="Root cause analysis")
    suggested_fix: str = Field(..., description="Suggested fix")


class WorkflowFix(BaseModel):
    """Workflow fix model."""

    type: Literal["add_secret", "fix_config", "fix_scanner", "fix_path", "other"] = Field(
        ..., description="Type of fix"
    )
    description: str = Field(..., description="Fix description")
    workflow_changes: dict[str, Any] = Field(
        default_factory=dict, description="Workflow changes"
    )
    new_workflow_content: str | None = Field(
        default=None, description="New workflow content"
    )


class RemediationPlan(BaseModel):
    """Remediation plan model."""

    failure_analysis: FailureAnalysis = Field(..., description="Failure analysis")
    fixes: list[WorkflowFix] = Field(default_factory=list, description="Fixes to apply")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score")
    explanation: str = Field(..., description="Explanation of remediation plan")


class RemediationResult(BaseModel):
    """Final remediation result."""

    success: bool = Field(..., description="Whether remediation succeeded")
    iterations: int = Field(..., description="Number of iterations")
    final_status: Literal["success", "failure", "max_iterations"] = Field(
        ..., description="Final status"
    )
    failure_history: list[FailureAnalysis] = Field(
        default_factory=list, description="Failure history"
    )
    applied_fixes: list[WorkflowFix] = Field(
        default_factory=list, description="Applied fixes"
    )


class ProgressUpdate(BaseModel):
    """Progress update model."""

    current: int = Field(..., description="Current item number")
    total: int = Field(..., description="Total items")
    repository: str = Field(..., description="Repository name")
    status: Literal[
        "analyzing", "strategizing", "executing", "remediating", "complete", "error"
    ] = Field(..., description="Current status")
    message: str = Field(..., description="Status message")


class ExecutionStatistics(BaseModel):
    """Statistics about execution."""

    average_analysis_time: float = Field(default=0.0, description="Average analysis time in seconds")
    average_strategy_time: float = Field(default=0.0, description="Average strategy time in seconds")
    average_execution_time: float = Field(default=0.0, description="Average execution time in seconds")
    average_remediation_iterations: float = Field(
        default=0.0, description="Average remediation iterations"
    )
    scanner_distribution: dict[str, int] = Field(
        default_factory=dict, description="Scanner type distribution"
    )
    failure_type_distribution: dict[str, int] = Field(
        default_factory=dict, description="Failure type distribution"
    )


class ExecutionSummary(BaseModel):
    """Comprehensive execution summary."""

    total_repositories: int = Field(..., description="Total number of repositories")
    successful: int = Field(..., description="Number of successful integrations")
    failed: int = Field(..., description="Number of failed integrations")
    skipped: int = Field(default=0, description="Number of skipped repositories")
    preflight_results: list[PreflightResult] = Field(
        default_factory=list, description="Preflight check results"
    )
    results: list[IntegrationResult] = Field(
        default_factory=list, description="Integration results"
    )
    start_time: datetime = Field(..., description="Execution start time")
    end_time: datetime | None = Field(default=None, description="Execution end time")
    duration_seconds: float = Field(default=0.0, description="Duration in seconds")
    statistics: ExecutionStatistics = Field(
        default_factory=ExecutionStatistics, description="Execution statistics"
    )

