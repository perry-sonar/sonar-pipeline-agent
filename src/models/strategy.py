from pydantic import BaseModel, Field
from typing import Literal


class SonarQubeStrategy(BaseModel):
    """Basic SonarQube integration strategy structure."""

    scanner_type: Literal[
        "dotnet-sonarscanner",
        "maven-sonarscanner",
        "sonarqube-scan-action",
        "sonar-scanner-cli",
    ] = Field(..., description="SonarQube scanner type")
    project_key: str = Field(..., description="SonarQube project key")
    organization_key: str = Field(..., description="SonarQube organization key")

