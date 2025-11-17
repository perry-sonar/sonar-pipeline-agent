from pydantic import BaseModel, Field
from typing import Literal, Any


class RepositoryContext(BaseModel):
    """Basic repository context structure."""

    name: str = Field(..., description="Repository name")
    full_name: str = Field(..., description="Full repository name (owner/repo)")
    ci_provider: Literal["github", "gitlab", "azure-devops", "bitbucket"] = Field(
        ..., description="CI/CD provider"
    )
    metadata: dict[str, Any] = Field(
        default_factory=dict, description="Additional repository metadata"
    )

