from ..models.result import PreflightResult
from ..models.config import AgentConfig
from ..clients.sonarqube import SonarQubeClient
from ..clients.github import GitHubClient


class PreflightChecker:
    """Preflight checks for configuration and connectivity."""

    def __init__(self, config: AgentConfig):
        self.config = config

    async def check_sonarqube_connectivity(self) -> PreflightResult:
        """Check SonarQube connectivity."""
        url = self.config.sonar_url or "https://sonarcloud.io"
        try:
            client = SonarQubeClient(url=url, token=self.config.sonar_token)
            connected = await client.verify_connectivity()
            await client.close()
            if connected:
                return PreflightResult(
                    check_name="SonarQube Connectivity",
                    success=True,
                    message=f"Successfully connected to {url}",
                )
            return PreflightResult(
                check_name="SonarQube Connectivity",
                success=False,
                message=f"Failed to connect to {url}",
                error="Connection failed",
            )
        except Exception as e:
            return PreflightResult(
                check_name="SonarQube Connectivity",
                success=False,
                message=f"Error connecting to SonarQube: {str(e)}",
                error=str(e),
            )

    async def check_sonarqube_authentication(self) -> PreflightResult:
        """Check SonarQube token authentication."""
        url = self.config.sonar_url or "https://sonarcloud.io"
        try:
            client = SonarQubeClient(url=url, token=self.config.sonar_token)
            valid = await client.verify_token()
            await client.close()
            if valid:
                return PreflightResult(
                    check_name="SonarQube Authentication",
                    success=True,
                    message="Token authentication successful",
                )
            return PreflightResult(
                check_name="SonarQube Authentication",
                success=False,
                message="Token authentication failed",
                error="Invalid token",
            )
        except Exception as e:
            return PreflightResult(
                check_name="SonarQube Authentication",
                success=False,
                message=f"Error validating token: {str(e)}",
                error=str(e),
            )

    async def check_organization_access(self) -> PreflightResult:
        """Check organization access."""
        url = self.config.sonar_url or "https://sonarcloud.io"
        try:
            client = SonarQubeClient(url=url, token=self.config.sonar_token)
            has_access = await client.verify_organization_access(
                self.config.sonar_organization
            )
            await client.close()
            if has_access:
                return PreflightResult(
                    check_name="Organization Access",
                    success=True,
                    message=f"Access to organization '{self.config.sonar_organization}' verified",
                )
            return PreflightResult(
                check_name="Organization Access",
                success=False,
                message=f"Cannot access organization '{self.config.sonar_organization}'",
                error="Organization not found or no access",
            )
        except Exception as e:
            return PreflightResult(
                check_name="Organization Access",
                success=False,
                message=f"Error checking organization access: {str(e)}",
                error=str(e),
            )

    async def check_github_authentication(self) -> PreflightResult:
        """Check GitHub token authentication."""
        try:
            client = GitHubClient(token=self.config.github_token)
            valid = await client.verify_token()
            await client.close()
            if valid:
                return PreflightResult(
                    check_name="GitHub Authentication",
                    success=True,
                    message="GitHub token authentication successful",
                )
            return PreflightResult(
                check_name="GitHub Authentication",
                success=False,
                message="GitHub token authentication failed",
                error="Invalid token",
            )
        except Exception as e:
            return PreflightResult(
                check_name="GitHub Authentication",
                success=False,
                message=f"Error validating GitHub token: {str(e)}",
                error=str(e),
            )

    async def check_llm_connectivity(self) -> PreflightResult:
        """Check LLM provider connectivity."""
        try:
            if self.config.llm_provider == "openrouter":
                import httpx

                async with httpx.AsyncClient() as client:
                    response = await client.get(
                        "https://openrouter.ai/api/v1/models",
                        headers={"Authorization": f"Bearer {self.config.llm_api_key}"},
                        timeout=10.0,
                    )
                    if response.status_code == 200:
                        return PreflightResult(
                            check_name="LLM Connectivity",
                            success=True,
                            message=f"Connected to {self.config.llm_provider}",
                        )
                    return PreflightResult(
                        check_name="LLM Connectivity",
                        success=False,
                        message=f"Failed to connect to {self.config.llm_provider}",
                        error=f"HTTP {response.status_code}",
                    )
            return PreflightResult(
                check_name="LLM Connectivity",
                success=False,
                message=f"LLM provider '{self.config.llm_provider}' not yet supported",
                error="Unsupported provider",
            )
        except Exception as e:
            return PreflightResult(
                check_name="LLM Connectivity",
                success=False,
                message=f"Error connecting to LLM provider: {str(e)}",
                error=str(e),
            )

    async def run_all_checks(self) -> list[PreflightResult]:
        """Run all preflight checks."""
        return [
            await self.check_sonarqube_connectivity(),
            await self.check_sonarqube_authentication(),
            await self.check_organization_access(),
            await self.check_github_authentication(),
            await self.check_llm_connectivity(),
        ]

