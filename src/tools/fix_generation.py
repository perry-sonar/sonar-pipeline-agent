"""Fix generation tools."""

from ..models.config import AgentConfig
from ..models.repository import RepositoryContext
from ..models.result import FailureAnalysis, WorkflowFix
from ..models.strategy import SonarQubeStrategy


async def generate_fix(
    failure_analysis: FailureAnalysis,
    workflow_content: str,
    strategy: SonarQubeStrategy,
    config: AgentConfig,
    context: RepositoryContext,
) -> WorkflowFix:
    """Generate fix using Remediation Agent."""
    from ..agents.remediation import generate_fix_with_agent

    fix = await generate_fix_with_agent(
        failure_analysis, workflow_content, strategy, config, context
    )
    return fix

