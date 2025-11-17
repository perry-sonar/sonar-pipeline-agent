"""Expert Agent for SonarQube guidance."""

from pydantic_ai import Agent

from ..models.config import AgentConfig
from ..models.repository import RepositoryContext
from ..models.strategy import ExpertResponse
from ..utils.logging_config import get_logger
from ..tools.expert_knowledge import (
    get_best_practices,
    search_documentation,
    troubleshoot_error,
)
from ..tools.scanner_validation import validate_scanner_choice

logger = get_logger(__name__)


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
    logger.info("Consulting expert agent")
    logger.debug(f"Question: {question[:200]}")
    if context:
        logger.debug(f"Repository context: {context.full_name}")
    
    agent = create_expert_agent(config)
    deps = context.full_name if context else None
    result = await agent.run(question, deps=deps)
    
    response = result.output
    logger.info(f"Expert consultation completed: confidence={response.confidence_score:.2f}, "
               f"recommendations={len(response.recommendations)}")
    return response


def _format_model_string(config: AgentConfig) -> str:
    """Format model string based on provider."""
    return config.format_model_string()

