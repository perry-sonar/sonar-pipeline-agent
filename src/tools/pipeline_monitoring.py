"""Pipeline monitoring tools."""

from typing import Any
from ..models.config import AgentConfig
from ..models.result import PipelineStatus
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

