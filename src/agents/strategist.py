"""Strategist Agent for SonarQube integration strategy creation."""

from pydantic_ai import Agent

from ..models.config import AgentConfig
from ..models.repository import RepositoryContext
from ..models.strategy import ExpertResponse, SonarQubeStrategy
from ..utils.logging_config import get_logger
from ..tools.project_key_generation import generate_project_key
from ..tools.scanner_selection import select_scanner
from ..tools.scanner_validation import validate_scanner_choice
from .expert import consult_expert

logger = get_logger(__name__)


def create_strategist_agent(config: AgentConfig) -> Agent[str, SonarQubeStrategy]:
    """Create Strategist Agent instance."""
    model_str = _format_model_string(config)
    system_prompt = """You are a SonarQube integration strategist. Your role is to:
1. Select the appropriate scanner based on repository analysis
2. Generate valid project keys
3. Plan workflow structure (jobs, steps, runners)
4. Identify required configuration parameters
5. Assess integration risks
6. Consult Expert Agent when confidence is low or guidance is needed
7. Generate confidence scores (0.0 to 1.0)

Scanner Selection Rules (STRICT):
- Use 'dotnet-sonarscanner' ONLY for .NET/C# projects
- Use 'maven-sonarscanner' for Java Maven projects
- Use 'sonarqube-scan-action' for JavaScript/TypeScript/Node.js
- Use 'sonar-scanner-cli' for other languages
- NEVER assume scanner type based on repository name alone

Always validate your scanner choice and consult Expert Agent when uncertain."""

    return Agent(
        model_str,
        output_type=SonarQubeStrategy,
        deps_type=AgentConfig,
        system_prompt=system_prompt,
        tools=[consult_expert_tool, select_scanner_tool, generate_project_key_tool, validate_scanner_tool],
    )


async def create_strategy(
    context: RepositoryContext,
    config: AgentConfig,
    force_expert_consultation: bool = False,
) -> SonarQubeStrategy:
    """Create SonarQube integration strategy."""
    logger.info(f"Creating strategy for repository: {context.full_name}")
    logger.debug(f"Languages: {context.languages}, Build systems: {context.build_systems}, "
                f"Force expert consultation: {force_expert_consultation}")
    
    agent = create_strategist_agent(config)
    
    prompt = _format_strategy_prompt(context, force_expert_consultation)
    logger.debug("Running strategist agent")
    result = await agent.run(prompt, deps=config)
    
    strategy = result.output
    logger.info(f"Strategy created: scanner={strategy.scanner_type}, "
               f"project_key={strategy.project_key}, confidence={strategy.confidence_score:.2f}")
    
    if force_expert_consultation or strategy.confidence_score < 0.7:
        logger.info(f"Consulting expert agent (force={force_expert_consultation}, "
                   f"confidence={strategy.confidence_score:.2f})")
        expert_response = await consult_expert(
            f"Review this strategy for {context.full_name}: {strategy.scanner_type}. Provide recommendations.",
            config,
            context,
        )
        strategy.expert_consultations.append(expert_response)
        logger.info("Expert consultation completed")
    
    return strategy


def _format_strategy_prompt(
    context: RepositoryContext,
    force_expert: bool = False,
) -> str:
    """Format prompt for strategy creation."""
    prompt = f"""Create a SonarQube integration strategy for repository: {context.full_name}

Repository Analysis:
- Languages: {', '.join(context.languages)}
- Build Systems: {', '.join(context.build_systems)}
- Test Frameworks: {', '.join(context.test_frameworks)}
- Coverage Tools: {', '.join(context.coverage_tools)}
- Project Structure: {context.project_structure}
- CI Provider: {context.ci_provider}
- Existing CI Files: {', '.join(context.existing_ci_files) if context.existing_ci_files else 'None'}
- Dependencies: {', '.join(f'{k}:{v}' for k, v in list(context.dependencies.items())[:5])}

"""
    if force_expert:
        prompt += "IMPORTANT: Consult Expert Agent for guidance before finalizing strategy.\n"
    
    prompt += "Generate a comprehensive strategy with workflow structure, configuration, risks, and confidence score."
    return prompt


def _format_model_string(config: AgentConfig) -> str:
    """Format model string based on provider."""
    return config.format_model_string()


async def consult_expert_tool(
    question: str,
    ctx: AgentConfig,
) -> ExpertResponse:
    """Tool for Strategist to consult Expert Agent."""
    from ..agents.expert import consult_expert
    return await consult_expert(question, ctx, None)


def select_scanner_tool(
    languages: list[str],
    build_systems: list[str],
) -> str:
    """Tool for selecting scanner based on languages and build systems."""
    from ..models.repository import RepositoryContext
    context = RepositoryContext(
        name="temp",
        full_name="temp/temp",
        url="https://github.com/temp/temp.git",
        languages=languages,
        build_systems=build_systems,
        ci_provider="github",
    )
    return select_scanner(context)


def generate_project_key_tool(
    repo_name: str,
    org_key: str,
    structure: str = "single-module",
) -> str:
    """Tool for generating project key."""
    return generate_project_key(repo_name, org_key, structure)


def validate_scanner_tool(
    scanner: str,
    languages: list[str],
    build_systems: list[str],
) -> tuple[bool, str]:
    """Tool for validating scanner choice."""
    from ..models.repository import RepositoryContext
    context = RepositoryContext(
        name="temp",
        full_name="temp/temp",
        url="https://github.com/temp/temp.git",
        languages=languages,
        build_systems=build_systems,
        ci_provider="github",
    )
    return validate_scanner_choice(scanner, context)

