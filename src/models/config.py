from pydantic import BaseModel, Field, field_validator
from typing import Literal
import os


class AgentConfig(BaseModel):
    """Configuration model with environment variable loading."""

    sonar_token: str = Field(..., description="SonarQube/SonarCloud authentication token")
    sonar_url: str | None = Field(
        default=None, description="SonarQube server URL (optional for SonarCloud)"
    )
    sonar_organization: str = Field(..., description="SonarQube organization key")
    github_token: str = Field(..., description="GitHub personal access token")
    github_organization: str | None = Field(
        default=None, description="Default GitHub organization (optional)"
    )
    llm_provider: Literal["openrouter", "openai", "anthropic"] = Field(
        default="openrouter", description="LLM provider"
    )
    llm_api_key: str = Field(..., description="LLM API key")
    llm_model: str = Field(
        default="anthropic/claude-3.5-sonnet",
        description="LLM model identifier",
    )
    max_parallel_workers: int = Field(
        default=4, ge=1, le=10, description="Number of parallel workers"
    )
    enable_parallel: bool = Field(
        default=True, description="Enable/disable parallel processing"
    )
    use_templates: bool = Field(
        default=True, description="Enable template reuse"
    )
    enable_learning: bool = Field(
        default=True, description="Enable learning system"
    )

    @field_validator("sonar_token", "github_token", "llm_api_key")
    @classmethod
    def validate_token_not_empty(cls, v: str) -> str:
        """Validate that tokens are not empty."""
        if not v or not v.strip():
            raise ValueError("Token cannot be empty")
        return v.strip()

    @classmethod
    def from_env(cls) -> "AgentConfig":
        """Load configuration from environment variables."""
        sonar_token = os.getenv("SONAR_TOKEN", "")
        sonar_organization = os.getenv("SONAR_ORGANIZATION", "")
        github_token = os.getenv("GITHUB_TOKEN", "")
        
        llm_provider = os.getenv("LLM_PROVIDER", "openrouter")
        llm_api_key = os.getenv("LLM_API_KEY", "")
        
        if not llm_api_key or not llm_api_key.strip():
            llm_api_key = os.getenv("OPENAI_API_KEY", "")
        if not llm_api_key or not llm_api_key.strip():
            llm_api_key = os.getenv("ANTHROPIC_API_KEY", "")
        if not llm_api_key or not llm_api_key.strip():
            llm_api_key = os.getenv("OPENROUTER_API_KEY", "")
        
        missing_fields = []
        if not sonar_token or not sonar_token.strip():
            missing_fields.append("SONAR_TOKEN")
        if not sonar_organization or not sonar_organization.strip():
            missing_fields.append("SONAR_ORGANIZATION")
        if not github_token or not github_token.strip():
            missing_fields.append("GITHUB_TOKEN")
        if not llm_api_key or not llm_api_key.strip():
            missing_fields.append(
                "LLM_API_KEY (or provider-specific: OPENAI_API_KEY, ANTHROPIC_API_KEY, OPENROUTER_API_KEY)"
            )
        
        if missing_fields:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing_fields)}. "
                f"Please set these in your .env file or environment. "
                f"See .env.example for a template."
            )
        
        return cls(
            sonar_token=sonar_token,
            sonar_url=os.getenv("SONAR_URL"),
            sonar_organization=sonar_organization,
            github_token=github_token,
            github_organization=os.getenv("GITHUB_ORGANIZATION"),
            llm_provider=llm_provider,
            llm_api_key=llm_api_key,
            llm_model=os.getenv("LLM_MODEL", "anthropic/claude-3.5-sonnet"),
            max_parallel_workers=int(os.getenv("MAX_PARALLEL_WORKERS", "4")),
            enable_parallel=os.getenv("ENABLE_PARALLEL", "true").lower() == "true",
            use_templates=os.getenv("USE_TEMPLATES", "true").lower() == "true",
            enable_learning=os.getenv("ENABLE_LEARNING", "true").lower() == "true",
        )

    def format_model_string(self) -> str:
        """Format model string for pydantic-ai based on provider.
        
        Normalizes model names by stripping provider prefixes if present.
        """
        model = self.llm_model
        
        if self.llm_provider == "openrouter":
            if model.startswith("openrouter:"):
                model = model.replace("openrouter:", "", 1)
            return f"openrouter:{model}"
        
        if self.llm_provider == "openai":
            if model.startswith("openai:"):
                model = model.replace("openai:", "", 1)
            if "/" in model and model.startswith("openai/"):
                model = model.replace("openai/", "", 1)
            return f"openai:{model}"
        
        if self.llm_provider == "anthropic":
            if model.startswith("anthropic:"):
                model = model.replace("anthropic:", "", 1)
            if "/" in model and model.startswith("anthropic/"):
                model = model.replace("anthropic/", "", 1)
            return f"anthropic:{model}"
        
        return f"openrouter:{model}"

    def mask_secrets(self) -> dict[str, str]:
        """Return configuration with masked secrets for display."""
        return {
            "sonar_token": "***" if self.sonar_token else "",
            "sonar_url": self.sonar_url or "",
            "sonar_organization": self.sonar_organization,
            "github_token": "***" if self.github_token else "",
            "github_organization": self.github_organization or "",
            "llm_provider": self.llm_provider,
            "llm_api_key": "***" if self.llm_api_key else "",
            "llm_model": self.llm_model,
            "max_parallel_workers": self.max_parallel_workers,
            "use_templates": self.use_templates,
            "enable_learning": self.enable_learning,
        }

