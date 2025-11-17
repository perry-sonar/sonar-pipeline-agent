from pydantic import BaseModel, Field
from typing import Literal, Any


class ExpertResponse(BaseModel):
    """Response from Expert Agent."""

    answer: str = Field(..., description="Answer to the question")
    confidence_score: float = Field(
        ..., ge=0.0, le=1.0, description="Confidence score (0.0 to 1.0)"
    )
    sources: list[str] = Field(default_factory=list, description="Source citations")
    recommendations: list[str] = Field(
        default_factory=list, description="Actionable recommendations"
    )


class WorkflowStep(BaseModel):
    """Workflow step definition."""

    name: str = Field(..., description="Step name")
    action: str = Field(..., description="Action or command to run")
    with_params: dict[str, Any] = Field(
        default_factory=dict, description="Parameters for the action"
    )


class WorkflowJob(BaseModel):
    """Workflow job definition."""

    name: str = Field(..., description="Job name")
    runs_on: str = Field(default="ubuntu-latest", description="Runner type")
    steps: list[WorkflowStep] = Field(default_factory=list, description="Job steps")


class WorkflowStructure(BaseModel):
    """Workflow structure planning."""

    jobs: list[WorkflowJob] = Field(default_factory=list, description="Workflow jobs")
    steps: list[WorkflowStep] = Field(
        default_factory=list, description="Global workflow steps"
    )
    runner: str = Field(default="ubuntu-latest", description="Default runner")
    caching: bool = Field(default=False, description="Enable dependency caching")
    quality_gate: bool = Field(default=True, description="Enable quality gate check")
    coverage_reporting: bool = Field(
        default=False, description="Enable coverage reporting"
    )


class SonarQubeStrategy(BaseModel):
    """Complete SonarQube integration strategy."""

    scanner_type: Literal[
        "dotnet-sonarscanner",
        "maven-sonarscanner",
        "sonarqube-scan-action",
        "sonar-scanner-cli",
    ] = Field(..., description="SonarQube scanner type")
    project_key: str = Field(..., description="SonarQube project key")
    organization_key: str = Field(..., description="SonarQube organization key")
    workflow_structure: WorkflowStructure = Field(
        default_factory=WorkflowStructure, description="Workflow structure planning"
    )
    configuration: dict[str, Any] = Field(
        default_factory=dict, description="Additional configuration parameters"
    )
    confidence_score: float = Field(
        ..., ge=0.0, le=1.0, description="Confidence score (0.0 to 1.0)"
    )
    risks: list[str] = Field(
        default_factory=list, description="Identified risks and challenges"
    )
    expert_consultations: list[ExpertResponse] = Field(
        default_factory=list, description="Expert agent consultations"
    )

