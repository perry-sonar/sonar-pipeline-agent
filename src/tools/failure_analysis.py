"""Failure analysis tools."""

from ..models.config import AgentConfig
from ..models.repository import RepositoryContext
from ..models.result import FailureAnalysis, FailureType
from .failure_detection import detect_failure_type


async def analyze_failure_logs(
    logs: str,
    context: RepositoryContext,
    config: AgentConfig,
) -> FailureAnalysis:
    """Analyze failure logs using Remediation Agent."""
    from ..agents.remediation import analyze_failure_with_agent

    failure_type = detect_failure_type(logs)
    analysis = await analyze_failure_with_agent(logs, failure_type, config, context)
    return analysis

