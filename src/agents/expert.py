"""Expert Agent for SonarQube guidance."""

from pydantic_ai import Agent

from ..models.config import AgentConfig
from ..models.repository import RepositoryContext
from ..models.strategy import ExpertResponse
from ..tools.expert_knowledge import (
    get_best_practices,
    search_documentation,
    troubleshoot_error,
)
from ..tools.scanner_validation import validate_scanner_choice


def create_expert_agent(config: AgentConfig) -> Agent[str, ExpertResponse]:
    """Create Expert Agent instance."""
    model_str = _format_model_string(config)
    system_prompt = """You are a SonarQube expert with deep knowledge of:
- Scanner selection and configuration
- Best practices for different languages and build systems
- Troubleshooting common errors
- Project setup and organization

Provide accurate, helpful answers with confidence scores and source citations.
Always validate scanner choices against repository context."""

    return Agent(
        model_str,
        output_type=ExpertResponse,
        system_prompt=system_prompt,
        tools=[search_documentation, validate_scanner_choice, get_best_practices, troubleshoot_error],
    )


async def consult_expert(
    question: str,
    config: AgentConfig,
    context: RepositoryContext | None = None,
) -> ExpertResponse:
    """Consult Expert Agent with a question."""
    agent = create_expert_agent(config)
    deps = context.full_name if context else None
    result = await agent.run(question, deps=deps)
    return result.output


def _format_model_string(config: AgentConfig) -> str:
    """Format model string based on provider."""
    if config.llm_provider == "openrouter":
        return f"openrouter:{config.llm_model}"
    if config.llm_provider == "openai":
        return f"openai:{config.llm_model}"
    if config.llm_provider == "anthropic":
        return f"anthropic:{config.llm_model}"
    return f"openrouter:{config.llm_model}"

