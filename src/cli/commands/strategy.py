"""Strategy generation command."""

import asyncio
import sys

import click

from ...graphs.strategy_graph import AnalyzeContext, StrategistState, create_strategy_graph
from ...models.config import AgentConfig
from ...models.repository import RepositoryInfo
from ...tools.repository_discovery import discover_repositories, filter_existing_integrations
from ...utils.logging_config import setup_logging, get_logger
from ..utils.analysis import analyze_single_repository
from ..utils.output import format_analyze_single_output

logger = get_logger(__name__)


def create_repo_info_from_target(target: str) -> RepositoryInfo:
    """Create RepositoryInfo from target string."""
    full_name = target if "/" in target else f"{target}/{target}"
    return RepositoryInfo(
        name=full_name.split("/")[-1],
        full_name=full_name,
        url=f"https://github.com/{full_name}.git",
        default_branch="main",
        ci_provider="github",
    )


async def generate_strategy_for_repository(
    target: str,
    config_obj: AgentConfig,
    output_format: str,
    consult_expert: bool,
    confidence_threshold: float,
) -> None:
    """Generate strategy for a single repository."""
    logger.info(f"Generating strategy for repository: {target}")
    repo_info = create_repo_info_from_target(target)
    logger.debug(f"Repository info: {repo_info.full_name}")
    
    from ..utils.analysis import analyze_single_repository
    context = await analyze_single_repository(repo_info, config_obj, output_format)

    if context is None:
        logger.error(f"Failed to analyze repository {target}")
        click.echo(f"Error: Failed to analyze repository {target}", err=True)
        sys.exit(1)

    logger.info(f"Repository analysis completed: {context.full_name}")
    logger.debug(f"Languages: {context.languages}, Build systems: {context.build_systems}")
    click.echo(f"Generating strategy for {context.full_name}...")
    
    logger.info("Creating strategy graph")
    graph = create_strategy_graph()
    state = StrategistState(
        repository_context=context,
        config=config_obj,
        confidence_threshold=confidence_threshold,
    )
    logger.debug(f"Confidence threshold: {confidence_threshold}, "
                f"Force expert consultation: {consult_expert}")

    result = await graph.run(AnalyzeContext(), state=state)

    if result.output is None:
        logger.error(f"Strategy generation failed: {', '.join(state.errors)}")
        click.echo(f"Error generating strategy: {', '.join(state.errors)}", err=True)
        sys.exit(1)

    strategy = result.output
    logger.info(f"Strategy generated successfully: scanner={strategy.scanner_type}, "
               f"project_key={strategy.project_key}, confidence={strategy.confidence_score:.2f}")

    if output_format == "json":
        import json
        click.echo(json.dumps(strategy.model_dump(), indent=2))
    else:
        click.echo(f"\nStrategy for {context.full_name}:")
        click.echo(f"  Scanner Type: {strategy.scanner_type}")
        click.echo(f"  Project Key: {strategy.project_key}")
        click.echo(f"  Organization: {strategy.organization_key}")
        click.echo(f"  Confidence Score: {strategy.confidence_score:.2f}")
        if strategy.risks:
            click.echo(f"  Risks: {', '.join(strategy.risks)}")
        if strategy.expert_consultations:
            click.echo(f"  Expert Consultations: {len(strategy.expert_consultations)}")


@click.command()
@click.argument("target", required=True)
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["json", "text"], case_sensitive=False),
    default="text",
    help="Output format",
)
@click.option(
    "--consult-expert",
    "consult_expert",
    is_flag=True,
    default=False,
    help="Force expert agent consultation",
)
@click.option(
    "--confidence-threshold",
    "confidence_threshold",
    type=float,
    default=0.7,
    help="Confidence threshold for expert consultation (0.0-1.0)",
)
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    default=False,
    help="Enable verbose logging",
)
@click.option(
    "--log-level",
    type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR"], case_sensitive=False),
    default=None,
    help="Set logging level explicitly",
)
def strategy(
    target: str,
    output_format: str,
    consult_expert: bool,
    confidence_threshold: float,
    verbose: bool,
    log_level: str | None,
) -> None:
    """Generate SonarQube integration strategy for a repository."""
    setup_logging(verbose=verbose, log_level=log_level)
    logger.info("Starting strategy generation")
    
    try:
        if not 0.0 <= confidence_threshold <= 1.0:
            logger.error(f"Invalid confidence threshold: {confidence_threshold}")
            click.echo("Error: confidence-threshold must be between 0.0 and 1.0", err=True)
            sys.exit(1)

        config_obj = AgentConfig.from_env()
        logger.debug(f"Configuration: output_format={output_format}, "
                    f"consult_expert={consult_expert}, confidence_threshold={confidence_threshold}")
        
        asyncio.run(
            generate_strategy_for_repository(
                target, config_obj, output_format, consult_expert, confidence_threshold
            )
        )
    except Exception as e:
        logger.exception(f"Error generating strategy: {e}")
        click.echo(f"Error generating strategy: {e}", err=True)
        sys.exit(1)

