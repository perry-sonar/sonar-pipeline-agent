"""Pipeline monitoring tools."""

import asyncio
from typing import Any
from ..models.config import AgentConfig
from ..models.result import PipelineStatus
from ..tools.wait_calculation import calculate_wait_time
from ..clients.github import (
    get_workflow_runs,
    get_workflow_run,
    get_workflow_jobs,
    get_job_logs,
    wait_for_workflow_completion,
)


async def monitor_pipeline(
    config: AgentConfig,
    repo: str,
    pr_url: str,
    branch: str | None = None,
) -> PipelineStatus:
    """Monitor pipeline for a PR."""
    runs = await get_workflow_runs(config.github_token, repo, branch, per_page=5)
    if not runs:
        return PipelineStatus(status="unknown", run_id=None)

    latest_run = runs[0]
    run_id = latest_run.get("id")
    status = latest_run.get("status", "unknown")
    conclusion = latest_run.get("conclusion")

    if status == "completed":
        final_status = "success" if conclusion == "success" else "failure"
        jobs = await get_workflow_jobs(config.github_token, repo, run_id)
        failed_jobs = [j for j in jobs if j.get("conclusion") == "failure"]
        logs = None
        if failed_jobs:
            job_id = failed_jobs[0].get("id")
            if job_id:
                logs = await get_job_logs(config.github_token, repo, job_id)
        return PipelineStatus(
            status=final_status,
            run_id=run_id,
            failed_jobs=failed_jobs,
            logs=logs,
        )

    return PipelineStatus(
        status="in_progress",
        run_id=run_id,
        failed_jobs=[],
        logs=None,
    )


async def check_pipeline_status(
    config: AgentConfig,
    repo: str,
    run_id: int,
) -> str:
    """Check pipeline status."""
    run = await get_workflow_run(config.github_token, repo, run_id)
    if not run:
        return "unknown"

    status = run.get("status", "unknown")
    conclusion = run.get("conclusion")

    if status == "completed":
        return conclusion or "unknown"
    if status == "in_progress" or status == "queued":
        return "in_progress"
    if status == "cancelled":
        return "cancelled"

    return "unknown"


async def get_failed_jobs(
    config: AgentConfig,
    repo: str,
    run_id: int,
) -> list[dict[str, Any]]:
    """Get failed jobs for a workflow run."""
    jobs = await get_workflow_jobs(config.github_token, repo, run_id)
    return [j for j in jobs if j.get("conclusion") == "failure"]


async def monitor_pipeline_simple(
    pr_url: str,
    repo: str,
    branch: str,
    config: AgentConfig,
    timeout: int = 600,
    output_format: str = "text",
) -> str:
    """Monitor pipeline execution until completion or timeout (no auto-fix)."""
    import click

    start_time = asyncio.get_event_loop().time()
    iteration = 0
    run_id: int | None = None

    while True:
        elapsed = asyncio.get_event_loop().time() - start_time
        if elapsed > timeout:
            if output_format == "text":
                click.echo(f"⏱️  Monitoring timeout after {timeout} seconds")
            return "timeout"

        runs = await get_workflow_runs(config.github_token, repo, branch, per_page=1)
        if not runs:
            wait_time = calculate_wait_time(None, iteration)
            await asyncio.sleep(wait_time)
            iteration += 1
            continue

        latest_run = runs[0]
        if not run_id:
            run_id = latest_run.get("id")

        status = await check_pipeline_status(config, repo, run_id)

        if status == "success":
            if output_format == "text":
                click.echo("✅ Pipeline completed successfully!")
            return "success"

        if status == "failure":
            if output_format == "text":
                click.echo("❌ Pipeline failed!")
                failed_jobs = await get_failed_jobs(config, repo, run_id)
                if failed_jobs:
                    click.echo(f"Failed jobs: {len(failed_jobs)}")
            return "failure"

        if status == "cancelled":
            if output_format == "text":
                click.echo("⚠️  Pipeline was cancelled")
            return "cancelled"

        if status == "in_progress":
            if output_format == "text" and iteration % 3 == 0:
                click.echo(f"⏳ Pipeline in progress... (elapsed: {int(elapsed)}s)")

        wait_time = calculate_wait_time(None, iteration)
        await asyncio.sleep(wait_time)
        iteration += 1

