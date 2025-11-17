"""Learning system data models."""

from pydantic import BaseModel, Field
from typing import Any
from datetime import datetime
from uuid import uuid4


class WorkflowTemplate(BaseModel):
    """Stored workflow template."""

    id: str = Field(default_factory=lambda: str(uuid4()), description="Template ID")
    repository_type: str = Field(..., description="Repository type identifier")
    scanner_type: str = Field(..., description="Scanner type")
    languages: list[str] = Field(default_factory=list, description="Programming languages")
    build_systems: list[str] = Field(default_factory=list, description="Build systems")
    project_structure: str = Field(..., description="Project structure type")
    workflow_content: str = Field(..., description="Workflow YAML content")
    success_count: int = Field(default=0, description="Number of successful uses")
    failure_count: int = Field(default=0, description="Number of failed uses")
    created_at: datetime = Field(default_factory=datetime.now, description="Creation timestamp")
    last_used: datetime | None = Field(default=None, description="Last usage timestamp")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class IntegrationInsight(BaseModel):
    """Integration insight model."""

    id: str = Field(default_factory=lambda: str(uuid4()), description="Insight ID")
    repository_type: str = Field(..., description="Repository type")
    scanner_type: str = Field(..., description="Scanner type used")
    success: bool = Field(..., description="Whether integration succeeded")
    key_findings: list[str] = Field(default_factory=list, description="Key findings")
    recommendations: list[str] = Field(default_factory=list, description="Recommendations")
    timestamp: datetime = Field(default_factory=datetime.now, description="Timestamp")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class Pattern(BaseModel):
    """Common pattern model."""

    pattern_type: str = Field(..., description="Pattern type")
    description: str = Field(..., description="Pattern description")
    frequency: int = Field(default=0, description="Pattern frequency")
    success_rate: float = Field(default=0.0, ge=0.0, le=1.0, description="Success rate")
    examples: list[str] = Field(default_factory=list, description="Example instances")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class SuccessStatistics(BaseModel):
    """Success statistics model."""

    repository_type: str = Field(..., description="Repository type")
    scanner_type: str = Field(..., description="Scanner type")
    total_attempts: int = Field(default=0, description="Total attempts")
    successful: int = Field(default=0, description="Successful attempts")
    failed: int = Field(default=0, description="Failed attempts")
    success_rate: float = Field(default=0.0, ge=0.0, le=1.0, description="Success rate")
    average_iterations: float = Field(default=0.0, description="Average remediation iterations")

