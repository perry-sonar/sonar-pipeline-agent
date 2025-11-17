"""Pipeline command for discovering, updating, and monitoring a single repository."""

import asyncio
import json
import tempfile
import time
from pathlib import Path

import click

from ...agents.scanner import analyze_repository
from ...agents.strategist import create_strategy
from ...graphs.executor_graph import ExecutorState, GenerateWorkflow, create_executor_graph
from ...graphs.remediation_graph import MonitorPipeline, create_remediation_graph
from ...graphs.scanner_graph import CloneRepository, ScannerState, create_scanner_graph
from ...models.config import AgentConfig
from ...models.repository import RepositoryContext, RepositoryInfo, RemediationState
from ...models.result import ExecutionResult, RemediationResult
from ...tools.pipeline_monitoring import monitor_pipeline_simple
from ...tools.repository_cloning import cleanup_repository
from ...utils.logging_config import setup_logging, get_logger
from pydantic_graph import End

logger = get_logger(__name__)


@click.command()
@click.argument("repository", required=True)
@click.option(
    "--dry-run",
    is_flag=True,
    default=False,
    help="Preview execution without creating files or PRs",
)
@click.option(
    "--update-existing",
    is_flag=True,
    default=False,
    help="Update existing PR if found",
)
@click.option(
    "--monitor/--no-monitor",
    default=True,
    help="Monitor pipeline after PR creation (default: enabled)",
)
@click.option(
    "--enable-remediation",
    is_flag=True,
    default=False,
    help="Enable automatic remediation of pipeline failures",
)
@click.option(
    "--max-iterations",
    type=int,
    default=5,
    help="Maximum remediation iterations (default: 5)",
)
@click.option(
    "--wait-timeout",
    type=int,
    default=600,
    help="Wait timeout for pipeline completion in seconds (default: 600)",
)
@click.option(
    "--output-format",
    type=click.Choice(["json", "text"], case_sensitive=False),
    default="text",
    help="Output format",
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
def pipeline(
    repository: str,
    dry_run: bool,
    update_existing: bool,
    monitor: bool,
    enable_remediation: bool,
    max_iterations: int,
    wait_timeout: int,
    output_format: str,
    verbose: bool,
    log_level: str | None,
) -> None:
    """Discover, update, and monitor SonarQube integration for a repository."""
    setup_logging(verbose=verbose, log_level=log_level)
    logger.info(f"Starting pipeline workflow for repository: {repository}")
    logger.debug(f"Configuration: dry_run={dry_run}, update_existing={update_existing}, "
                f"monitor={monitor}, enable_remediation={enable_remediation}, "
                f"max_iterations={max_iterations}, wait_timeout={wait_timeout}")
    
    start_time = time.time()
    try:
        config_obj = AgentConfig.from_env()
        logger.debug(f"Configuration loaded: provider={config_obj.llm_provider}, "
                     f"model={config_obj.llm_model}, parallel={config_obj.enable_parallel}")
        asyncio.run(
            _run_pipeline_workflow(
                repository,
                config_obj,
                dry_run,
                update_existing,
                monitor,
                enable_remediation,
                max_iterations,
                wait_timeout,
                output_format,
            )
        )
    except Exception as e:
        logger.exception(f"Fatal error in pipeline workflow: {e}")
        raise
    finally:
        elapsed = time.time() - start_time
        logger.info(f"Pipeline workflow completed in {elapsed:.2f} seconds")


async def _run_pipeline_workflow(
    repository: str,
    config: AgentConfig,
    dry_run: bool,
    update_existing: bool,
    monitor: bool,
    enable_remediation: bool,
    max_iterations: int,
    wait_timeout: int,
    output_format: str,
) -> None:
    """Run complete pipeline workflow: discover → update → monitor."""
    temp_dir = Path(tempfile.mkdtemp())
    logger.debug(f"Created temporary directory: {temp_dir}")

    try:
        # Discovery Phase
        discovery_start = time.time()
        if output_format == "text":
            click.echo("=== Discovery Phase ===")
            click.echo(f"Analyzing repository: {repository}")
        
        logger.info(f"Starting discovery phase for {repository}")
        logger.debug(f"Temporary directory: {temp_dir}")

        repository_context, discovery_error = await _discover_repository(
            repository, config, temp_dir, output_format
        )

        discovery_elapsed = time.time() - discovery_start
        logger.info(f"Discovery phase completed in {discovery_elapsed:.2f} seconds")

        if not repository_context:
            error_msg = discovery_error or "Failed to discover repository"
            logger.error(f"Discovery failed: {error_msg}")
            click.echo(f"Error: {error_msg}", err=True)
            if output_format == "json":
                click.echo(json.dumps({"success": False, "error": error_msg}))
            return

        logger.info(f"Repository discovered: {repository_context.full_name}")
        logger.debug(f"Languages: {repository_context.languages}, "
                    f"Build systems: {repository_context.build_systems}, "
                    f"CI provider: {repository_context.ci_provider}")

        # Update Phase
        update_start = time.time()
        if output_format == "text":
            click.echo("\n=== Update Phase ===")
            click.echo("Creating/updating SonarQube integration...")
        
        logger.info("Starting update phase")

        execution_result = await _update_integration(
            repository_context,
            config,
            dry_run,
            update_existing,
            output_format,
        )

        update_elapsed = time.time() - update_start
        logger.info(f"Update phase completed in {update_elapsed:.2f} seconds")

        if not execution_result or not execution_result.success:
            logger.error("Integration update failed")
            if execution_result and execution_result.errors:
                for error in execution_result.errors:
                    logger.error(f"  Error: {error}")
            if output_format == "text":
                click.echo("❌ Integration update failed!")
                if execution_result and execution_result.errors:
                    for error in execution_result.errors:
                        click.echo(f"  - {error}")
            elif output_format == "json":
                result_data = (
                    execution_result.model_dump() if execution_result else {"success": False}
                )
                click.echo(json.dumps(result_data, indent=2))
            return

        logger.info("Integration update successful")
        if execution_result.pr_url:
            logger.info(f"Pull request created: {execution_result.pr_url}")
        if execution_result.branch_name:
            logger.debug(f"Branch: {execution_result.branch_name}")
        if execution_result.workflow_path:
            logger.debug(f"Workflow path: {execution_result.workflow_path}")

        if output_format == "text":
            click.echo("✅ Integration update successful!")
            if execution_result.pr_url:
                click.echo(f"Pull Request: {execution_result.pr_url}")
            if execution_result.branch_name:
                click.echo(f"Branch: {execution_result.branch_name}")

        # Monitoring Phase
        if monitor and execution_result.pr_url and not dry_run:
            monitor_start = time.time()
            if output_format == "text":
                click.echo("\n=== Monitoring Phase ===")
                click.echo("Monitoring pipeline execution...")
            
            logger.info("Starting monitoring phase")
            logger.debug(f"Remediation enabled: {enable_remediation}, "
                        f"Max iterations: {max_iterations}, "
                        f"Wait timeout: {wait_timeout}s")

            monitoring_result = await _monitor_pipeline(
                execution_result,
                repository_context,
                config,
                enable_remediation,
                max_iterations,
                wait_timeout,
                output_format,
            )

            monitor_elapsed = time.time() - monitor_start
            logger.info(f"Monitoring phase completed in {monitor_elapsed:.2f} seconds")

            if output_format == "text":
                _output_monitoring_result(monitoring_result, enable_remediation)
            elif output_format == "json":
                result_data = {
                    "execution": execution_result.model_dump(),
                    "monitoring": (
                        monitoring_result.model_dump()
                        if isinstance(monitoring_result, RemediationResult)
                        else {"status": str(monitoring_result)}
                    ),
                }
                click.echo(json.dumps(result_data, indent=2))
        elif output_format == "json":
            click.echo(json.dumps(execution_result.model_dump(), indent=2))
        else:
            logger.info("Monitoring skipped (dry_run or no PR URL)")

    except Exception as e:
        logger.exception(f"Unexpected error in pipeline workflow: {e}")
        click.echo(f"Error: {e}", err=True)
        if output_format == "json":
            click.echo(json.dumps({"success": False, "error": str(e)}))
    finally:
        if temp_dir.exists():
            logger.debug(f"Cleaning up temporary directory: {temp_dir}")
            cleanup_repository(temp_dir)
            logger.debug("Temporary directory cleaned up")


async def _discover_repository(
    repository: str,
    config: AgentConfig,
    temp_dir: Path,
    output_format: str,
) -> tuple[RepositoryContext | None, str | None]:
    """Discover and analyze repository using scanner graph.
    
    Returns:
        Tuple of (repository_context, error_message)
    """
    try:
        logger.debug(f"Creating RepositoryInfo for {repository}")
        repo_info = RepositoryInfo(
            name=repository.split("/")[-1],
            full_name=repository,
            url=f"https://github.com/{repository}.git",
            default_branch="main",
            ci_provider="github",
        )
        logger.debug(f"Repository URL: {repo_info.url}")

        logger.debug("Creating scanner graph")
        graph = create_scanner_graph()
        state = ScannerState(
            repository_info=repo_info,
            temp_dir=temp_dir,
            config=config,
        )

        logger.info("Running scanner graph to clone and analyze repository")
        clone_start = time.time()
        result = await graph.run(CloneRepository(), state=state)
        clone_elapsed = time.time() - clone_start
        logger.debug(f"Scanner graph completed in {clone_elapsed:.2f} seconds")

        if result.output is None:
            error_msg = ", ".join(state.errors) if state.errors else "Unknown error during discovery"
            logger.error(f"Scanner graph returned None output. Errors: {state.errors}")
            if output_format == "text":
                click.echo(f"Discovery errors: {error_msg}", err=True)
            return None, error_msg

        if not isinstance(result.output, RepositoryContext):
            error_msg = f"Unexpected output type: {type(result.output)}, expected RepositoryContext"
            logger.error(f"Unexpected output type: {type(result.output)}")
            if output_format == "text":
                click.echo(f"Discovery error: {error_msg}", err=True)
            return None, error_msg

        repository_context = result.output
        logger.info(f"Repository context created successfully")
        logger.debug(f"Detected {len(repository_context.languages)} languages, "
                    f"{len(repository_context.build_systems)} build systems")
        
        if output_format == "text":
            click.echo(f"✅ Discovered: {repository_context.full_name}")
            click.echo(f"Languages: {', '.join(repository_context.languages) or 'None'}")
            click.echo(
                f"Build systems: {', '.join(repository_context.build_systems) or 'None'}"
            )
        return repository_context, None
    except Exception as e:
        error_msg = f"Discovery error: {str(e)}"
        logger.exception(f"Exception during discovery: {e}")
        if output_format == "text":
            click.echo(error_msg, err=True)
        return None, error_msg


async def _update_integration(
    repository_context,
    config: AgentConfig,
    dry_run: bool,
    update_existing: bool,
    output_format: str,
) -> ExecutionResult | None:
    """Update integration using executor graph."""
    try:
        logger.info("Creating integration strategy")
        strategy_start = time.time()
        strategy = await create_strategy(repository_context, config)
        strategy_elapsed = time.time() - strategy_start
        logger.info(f"Strategy created in {strategy_elapsed:.2f} seconds")
        logger.debug(f"Strategy: scanner={strategy.scanner_type}, "
                    f"project_key={strategy.project_key}, "
                    f"confidence={strategy.confidence_score}")

        if dry_run:
            logger.info("Dry run mode - generating preview only")
            from ...tools.dry_run import preview_execution

            preview = preview_execution(strategy, repository_context)
            logger.debug(f"Preview: branch={preview.branch_name}, pr_title={preview.pr_title}")
            if output_format == "text":
                click.echo("=== Dry Run Preview ===")
                click.echo(f"Branch Name: {preview.branch_name}")
                click.echo(f"PR Title: {preview.pr_title}")
            return ExecutionResult(
                success=True,
                branch_name=preview.branch_name,
                workflow_path=".github/workflows/sonarcloud.yml",
                errors=[],
            )

        logger.info("Creating executor graph")
        graph = create_executor_graph()
        state = ExecutorState(
            strategy=strategy,
            repository_context=repository_context,
            dry_run=dry_run,
            update_existing=update_existing,
            config=config,
        )

        logger.info("Running executor graph to generate workflow and create PR")
        executor_start = time.time()
        result = await graph.run(GenerateWorkflow(), state=state)
        executor_elapsed = time.time() - executor_start
        logger.info(f"Executor graph completed in {executor_elapsed:.2f} seconds")

        if isinstance(result, End) and isinstance(result.output, ExecutionResult):
            exec_result = result.output
            if exec_result.success:
                logger.info("Workflow generation and PR creation successful")
            else:
                logger.warning(f"Workflow generation completed with errors: {exec_result.errors}")
            return exec_result

        logger.warning("Executor graph did not return expected ExecutionResult")
        return None
    except Exception as e:
        logger.exception(f"Exception during update integration: {e}")
        if output_format == "text":
            click.echo(f"Update error: {e}", err=True)
        return ExecutionResult(success=False, errors=[str(e)])


async def _monitor_pipeline(
    execution_result: ExecutionResult,
    repository_context,
    config: AgentConfig,
    enable_remediation: bool,
    max_iterations: int,
    wait_timeout: int,
    output_format: str,
):
    """Monitor pipeline execution."""
    if not execution_result.pr_url or not execution_result.branch_name:
        logger.warning("Cannot monitor pipeline: missing PR URL or branch name")
        return None

    logger.info(f"Starting pipeline monitoring for PR: {execution_result.pr_url}")
    logger.debug(f"Branch: {execution_result.branch_name}, "
                f"Remediation: {enable_remediation}")

    if enable_remediation:
        logger.info(f"Remediation enabled with max {max_iterations} iterations")
        return await _monitor_with_remediation(
            execution_result.pr_url,
            execution_result.branch_name,
            repository_context,
            config,
            max_iterations,
            output_format,
        )

    logger.info("Using simple monitoring (no remediation)")
    return await monitor_pipeline_simple(
        execution_result.pr_url,
        repository_context.full_name,
        execution_result.branch_name,
        config,
        wait_timeout,
        output_format,
    )


async def _monitor_with_remediation(
    pr_url: str,
    branch_name: str,
    repository_context,
    config: AgentConfig,
    max_iterations: int,
    output_format: str,
) -> RemediationResult | None:
    """Monitor pipeline with automatic remediation."""
    try:
        logger.info(f"Setting up remediation monitoring for PR: {pr_url}")
        from ...agents.scanner import analyze_repository
        from ...agents.strategist import create_strategy
        import tempfile
        from pathlib import Path

        temp_dir = Path(tempfile.mkdtemp())
        logger.debug(f"Created temporary directory for remediation: {temp_dir}")

        try:
            repo_info = RepositoryInfo(
                name=repository_context.name,
                full_name=repository_context.full_name,
                url=repository_context.url,
                default_branch=repository_context.ci_provider,
                ci_provider=repository_context.ci_provider,
            )

            clone_path = temp_dir / repo_info.name
            logger.debug(f"Clone path: {clone_path}")

            logger.info("Re-analyzing repository for remediation")
            analysis_start = time.time()
            repository_context_updated = await analyze_repository(
                repo_info,
                clone_path,
                temp_dir,
                config,
            )
            analysis_elapsed = time.time() - analysis_start
            logger.debug(f"Repository re-analysis completed in {analysis_elapsed:.2f} seconds")

            logger.info("Creating strategy for remediation")
            strategy = await create_strategy(repository_context_updated, config)

            logger.info("Creating remediation graph")
            graph = create_remediation_graph()
            state = RemediationState(
                pr_url=pr_url,
                branch_name=branch_name,
                max_iterations=max_iterations,
                repository_context=repository_context_updated,
                strategy=strategy,
                config=config,
            )

            logger.info(f"Starting remediation monitoring (max {max_iterations} iterations)")
            remediation_start = time.time()
            result = await graph.run(MonitorPipeline(), state=state)
            remediation_elapsed = time.time() - remediation_start
            logger.info(f"Remediation monitoring completed in {remediation_elapsed:.2f} seconds")

            if isinstance(result, End) and isinstance(result.output, RemediationResult):
                remediation_result = result.output
                logger.info(f"Remediation result: success={remediation_result.success}, "
                           f"iterations={remediation_result.iterations}, "
                           f"final_status={remediation_result.final_status}")
                if remediation_result.applied_fixes:
                    logger.info(f"Applied {len(remediation_result.applied_fixes)} fixes")
                return remediation_result

            logger.warning("Remediation graph did not return expected RemediationResult")
            return None
        finally:
            if temp_dir.exists():
                logger.debug(f"Cleaning up remediation temporary directory: {temp_dir}")
                cleanup_repository(temp_dir)
    except Exception as e:
        logger.exception(f"Exception during remediation monitoring: {e}")
        if output_format == "text":
            click.echo(f"Remediation error: {e}", err=True)
        return None


def _output_monitoring_result(result, enable_remediation: bool) -> None:
    """Output monitoring results."""
    if not result:
        logger.warning("Monitoring completed but no result returned")
        click.echo("Monitoring completed (no result)")
        return

    if isinstance(result, RemediationResult):
        logger.info(f"Remediation result: success={result.success}, "
                   f"iterations={result.iterations}, final_status={result.final_status}")
        if result.success:
            click.echo("✅ Pipeline remediation successful!")
            click.echo(f"Iterations: {result.iterations}")
            click.echo(f"Final Status: {result.final_status}")
        else:
            click.echo("❌ Pipeline remediation failed!")
            click.echo(f"Iterations: {result.iterations}")
            click.echo(f"Final Status: {result.final_status}")
            if result.failure_history:
                logger.debug(f"Failure history: {len(result.failure_history)} failures")
                click.echo("\nFailure History:")
                for i, failure in enumerate(result.failure_history, 1):
                    logger.debug(f"Failure {i}: {failure.failure_type.value} - {failure.error_message}")
                    click.echo(
                        f"  {i}. {failure.failure_type.value}: {failure.error_message}"
                    )
            if result.applied_fixes:
                logger.info(f"Applied {len(result.applied_fixes)} fixes")
                click.echo("\nApplied Fixes:")
                for i, fix in enumerate(result.applied_fixes, 1):
                    logger.debug(f"Fix {i}: {fix.type} - {fix.description}")
                    click.echo(f"  {i}. {fix.type}: {fix.description}")
    else:
        status_str = str(result)
        logger.info(f"Pipeline monitoring status: {status_str}")
        if status_str == "success":
            click.echo("✅ Pipeline execution successful!")
        elif status_str == "failure":
            click.echo("❌ Pipeline execution failed!")
        else:
            click.echo(f"Pipeline status: {status_str}")

