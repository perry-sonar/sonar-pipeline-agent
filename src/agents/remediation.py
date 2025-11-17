"""Remediation Agent for pipeline failure analysis and fixing."""

from pydantic_ai import Agent

from ..models.config import AgentConfig
from ..models.repository import RepositoryContext
from ..models.result import FailureAnalysis, FailureType, RemediationPlan, WorkflowFix
from ..models.strategy import SonarQubeStrategy
from ..tools.fix_applicators import (
    apply_config_fix,
    apply_path_fix,
    apply_scanner_fix,
    apply_secret_fix,
)
from .expert import consult_expert


def create_remediation_agent(config: AgentConfig) -> Agent[str, RemediationPlan]:
    """Create Remediation Agent instance."""
    model_str = _format_model_string(config)
    system_prompt = """You are a Remediation Agent responsible for analyzing SonarQube pipeline failures and generating fixes.

Your role is to:
1. Analyze failure logs to identify root causes
2. Categorize failure types (secret_missing, config_error, scanner_error, auth_error, network_error)
3. Generate targeted fixes for workflow files
4. Consult Expert Agent for complex failures
5. Provide confidence scores (0.0 to 1.0) for fixes
6. Explain remediation plans clearly

Failure Analysis:
- Extract relevant error messages from logs
- Identify root causes
- Suggest specific fixes
- Consider repository context and strategy

Fix Generation:
- Generate minimal, targeted fixes
- Validate fixes before suggesting
- Use appropriate fix applicators
- Ensure fixes are compatible with workflow structure

Always consult Expert Agent for complex or uncertain failures."""

    return Agent(
        model_str,
        output_type=RemediationPlan,
        deps_type=AgentConfig,
        system_prompt=system_prompt,
        tools=[
            analyze_failure_tool,
            generate_fix_tool,
            consult_expert_tool,
            apply_secret_fix_tool,
            apply_config_fix_tool,
            apply_scanner_fix_tool,
        ],
    )


async def analyze_failure_with_agent(
    logs: str,
    failure_type: FailureType,
    config: AgentConfig,
    context: RepositoryContext | None = None,
) -> FailureAnalysis:
    """Analyze failure using Remediation Agent."""
    agent = create_remediation_agent(config)
    prompt = f"""Analyze this SonarQube pipeline failure:

Failure Type: {failure_type.value}
Logs:
{logs[:2000]}

Repository Context:
{_format_context(context) if context else "Not available"}

Provide detailed failure analysis with root cause and suggested fix."""

    result = await agent.run(prompt, deps=config)
    plan = result.output
    return plan.failure_analysis


async def generate_fix_with_agent(
    failure_analysis: FailureAnalysis,
    workflow_content: str,
    strategy: SonarQubeStrategy,
    config: AgentConfig,
    context: RepositoryContext,
) -> WorkflowFix:
    """Generate fix using Remediation Agent."""
    agent = create_remediation_agent(config)
    prompt = f"""Generate a fix for this failure:

Failure Analysis:
- Type: {failure_analysis.failure_type.value}
- Error: {failure_analysis.error_message}
- Root Cause: {failure_analysis.root_cause}
- Suggested Fix: {failure_analysis.suggested_fix}

Current Workflow:
{workflow_content[:1000]}

Strategy:
- Scanner: {strategy.scanner_type}
- Project Key: {strategy.project_key}
- Organization: {strategy.organization_key}

Generate a WorkflowFix with new_workflow_content."""

    result = await agent.run(prompt, deps=config)
    plan = result.output
    if plan.fixes:
        return plan.fixes[0]

    return WorkflowFix(
        type="other",
        description=f"Fix for {failure_analysis.failure_type.value}",
        workflow_changes={},
        new_workflow_content=workflow_content,
    )


def _format_context(context: RepositoryContext | None) -> str:
    """Format repository context for prompt."""
    if not context:
        return ""
    return f"""
- Languages: {', '.join(context.languages)}
- Build Systems: {', '.join(context.build_systems)}
- Project Structure: {context.project_structure}
"""


def _format_model_string(config: AgentConfig) -> str:
    """Format model string based on provider."""
    if config.llm_provider == "openrouter":
        return f"openrouter:{config.llm_model}"
    if config.llm_provider == "openai":
        return f"openai:{config.llm_model}"
    if config.llm_provider == "anthropic":
        return f"anthropic:{config.llm_model}"
    return f"openrouter:{config.llm_model}"


async def analyze_failure_tool(
    logs: str,
    failure_type: str,
) -> dict[str, str]:
    """Tool for analyzing failure."""
    from ..tools.failure_detection import detect_failure_type
    from ..models.result import FailureType

    detected_type = detect_failure_type(logs)
    error_lines = [line for line in logs.split("\n") if "error" in line.lower()][:5]

    return {
        "failure_type": detected_type.value,
        "error_message": "\n".join(error_lines),
        "log_excerpt": logs[:500],
    }


async def generate_fix_tool(
    failure_type: str,
    workflow_content: str,
    project_key: str,
    org_key: str,
) -> str:
    """Tool for generating fix."""
    from ..models.result import FailureType

    if failure_type == FailureType.SECRET_MISSING.value:
        return apply_secret_fix(workflow_content)
    if failure_type == FailureType.CONFIG_ERROR.value:
        return apply_config_fix(workflow_content, project_key, org_key)
    return workflow_content


async def consult_expert_tool(
    question: str,
    ctx: AgentConfig,
) -> dict[str, str]:
    """Tool for consulting Expert Agent."""
    from ..agents.expert import consult_expert

    response = await consult_expert(question, ctx, None)
    return {
        "answer": response.answer,
        "recommendations": "\n".join(response.recommendations),
    }


async def apply_secret_fix_tool(workflow: str) -> str:
    """Tool for applying secret fix."""
    return apply_secret_fix(workflow)


async def apply_config_fix_tool(
    workflow: str,
    project_key: str,
    org_key: str,
) -> str:
    """Tool for applying config fix."""
    return apply_config_fix(workflow, project_key, org_key)


async def apply_scanner_fix_tool(
    workflow: str,
    scanner_type: str,
) -> str:
    """Tool for applying scanner fix."""
    return apply_scanner_fix(workflow, scanner_type)

