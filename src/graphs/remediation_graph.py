"""Remediation graph for pipeline failure remediation."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass

from pydantic_graph import BaseNode, End, Graph, GraphRunContext

from ..models.config import AgentConfig
from ..models.repository import RemediationState
from ..models.result import FailureAnalysis, RemediationResult
from ..tools.failure_analysis import analyze_failure_logs
from ..tools.fix_application import apply_fix_to_repository
from ..tools.fix_generation import generate_fix
from ..tools.iteration_management import should_continue_remediation
from ..tools.pipeline_monitoring import check_pipeline_status, get_failed_jobs
from ..tools.wait_calculation import calculate_wait_time
from ..clients.github import get_job_logs, get_workflow_runs


@dataclass
class MonitorPipeline(BaseNode[RemediationState]):
    """Monitor pipeline node."""

    async def run(
        self, ctx: GraphRunContext[RemediationState]
    ) -> CheckStatus | End[RemediationResult]:
        if not ctx.state.pr_url or not ctx.state.config or not ctx.state.repository_context:
            ctx.state.errors.append("Missing pr_url, config, or repository_context")
            return End(
                RemediationResult(
                    success=False,
                    iterations=ctx.state.iteration_count,
                    final_status="failure",
                    failure_history=ctx.state.failure_history,
                    applied_fixes=[],
                )
            )

        if ctx.state.iteration_count >= ctx.state.max_iterations:
            return End(
                RemediationResult(
                    success=False,
                    iterations=ctx.state.iteration_count,
                    final_status="max_iterations",
                    failure_history=ctx.state.failure_history,
                    applied_fixes=[],
                )
            )

        if not should_continue_remediation(ctx.state):
            return End(
                RemediationResult(
                    success=False,
                    iterations=ctx.state.iteration_count,
                    final_status="failure",
                    failure_history=ctx.state.failure_history,
                    applied_fixes=[],
                )
            )

        return CheckStatus()


@dataclass
class CheckStatus(BaseNode[RemediationState]):
    """Check pipeline status node."""

    async def run(
        self, ctx: GraphRunContext[RemediationState]
    ) -> DetectFailure | End[RemediationResult]:
        if not ctx.state.config or not ctx.state.repository_context:
            ctx.state.errors.append("Missing config or repository_context")
            return End(
                RemediationResult(
                    success=False,
                    iterations=ctx.state.iteration_count,
                    final_status="failure",
                    failure_history=ctx.state.failure_history,
                    applied_fixes=[],
                )
            )

        repo = ctx.state.repository_context.full_name
        branch = ctx.state.branch_name

        if not ctx.state.run_id:
            runs = await get_workflow_runs(ctx.state.config.github_token, repo, branch, per_page=1)
            if runs:
                ctx.state.run_id = runs[0].get("id")

        if not ctx.state.run_id:
            wait_time = calculate_wait_time(ctx.state.repository_context, ctx.state.iteration_count)
            await asyncio.sleep(wait_time)
            return MonitorPipeline()

        status = await check_pipeline_status(ctx.state.config, repo, ctx.state.run_id)

        if status == "success":
            return End(
                RemediationResult(
                    success=True,
                    iterations=ctx.state.iteration_count,
                    final_status="success",
                    failure_history=ctx.state.failure_history,
                    applied_fixes=[],
                )
            )

        if status == "failure":
            return DetectFailure()

        if status == "in_progress":
            wait_time = calculate_wait_time(ctx.state.repository_context, ctx.state.iteration_count)
            await asyncio.sleep(wait_time)
            return CheckStatus()

        wait_time = calculate_wait_time(ctx.state.repository_context, ctx.state.iteration_count)
        await asyncio.sleep(wait_time)
        return MonitorPipeline()


@dataclass
class DetectFailure(BaseNode[RemediationState]):
    """Detect failure node."""

    logs: str = ""

    async def run(
        self, ctx: GraphRunContext[RemediationState]
    ) -> AnalyzeFailure | End[RemediationResult]:
        if not ctx.state.config or not ctx.state.repository_context or not ctx.state.run_id:
            ctx.state.errors.append("Missing required state for failure detection")
            return End(
                RemediationResult(
                    success=False,
                    iterations=ctx.state.iteration_count,
                    final_status="failure",
                    failure_history=ctx.state.failure_history,
                    applied_fixes=[],
                )
            )

        repo = ctx.state.repository_context.full_name
        failed_jobs = await get_failed_jobs(ctx.state.config, repo, ctx.state.run_id)

        if not failed_jobs:
            wait_time = calculate_wait_time(ctx.state.repository_context, ctx.state.iteration_count)
            await asyncio.sleep(wait_time)
            return CheckStatus()

        job_id = failed_jobs[0].get("id")
        if job_id:
            logs = await get_job_logs(ctx.state.config.github_token, repo, job_id)
            if logs:
                from ..tools.failure_detection import is_sonarqube_related_failure

                if is_sonarqube_related_failure(logs):
                    return AnalyzeFailure(logs=logs)
                else:
                    return End(
                        RemediationResult(
                            success=False,
                            iterations=ctx.state.iteration_count,
                            final_status="failure",
                            failure_history=ctx.state.failure_history,
                            applied_fixes=[],
                        )
                    )

        return End(
            RemediationResult(
                success=False,
                iterations=ctx.state.iteration_count,
                final_status="failure",
                failure_history=ctx.state.failure_history,
                applied_fixes=[],
            )
        )


@dataclass
class AnalyzeFailure(BaseNode[RemediationState]):
    """Analyze failure node."""

    logs: str = ""

    async def run(
        self, ctx: GraphRunContext[RemediationState]
    ) -> GenerateFix | End[RemediationResult]:
        if not ctx.state.config or not ctx.state.repository_context:
            ctx.state.errors.append("Missing config or repository_context")
            return End(
                RemediationResult(
                    success=False,
                    iterations=ctx.state.iteration_count,
                    final_status="failure",
                    failure_history=ctx.state.failure_history,
                    applied_fixes=[],
                )
            )

        try:
            analysis = await analyze_failure_logs(
                self.logs,
                ctx.state.repository_context,
                ctx.state.config,
            )
            ctx.state.failure_history.append(analysis)
            ctx.state.iteration_count += 1
            return GenerateFix()
        except Exception as e:
            ctx.state.errors.append(f"Failure analysis failed: {e}")
            return End(
                RemediationResult(
                    success=False,
                    iterations=ctx.state.iteration_count,
                    final_status="failure",
                    failure_history=ctx.state.failure_history,
                    applied_fixes=[],
                )
            )


@dataclass
class GenerateFix(BaseNode[RemediationState]):
    """Generate fix node."""

    async def run(
        self, ctx: GraphRunContext[RemediationState]
    ) -> ApplyFix | End[RemediationResult]:
        if (
            not ctx.state.config
            or not ctx.state.repository_context
            or not ctx.state.strategy
            or not ctx.state.failure_history
        ):
            ctx.state.errors.append("Missing required state for fix generation")
            return End(
                RemediationResult(
                    success=False,
                    iterations=ctx.state.iteration_count,
                    final_status="failure",
                    failure_history=ctx.state.failure_history,
                    applied_fixes=[],
                )
            )

        try:
            from ..clients.github import get_file_content

            workflow_content = await get_file_content(
                ctx.state.config.github_token,
                ctx.state.repository_context.full_name,
                ctx.state.workflow_path,
                ctx.state.branch_name or "main",
            )

            if not workflow_content:
                ctx.state.errors.append("Could not retrieve workflow content")
                return End(
                    RemediationResult(
                        success=False,
                        iterations=ctx.state.iteration_count,
                        final_status="failure",
                        failure_history=ctx.state.failure_history,
                        applied_fixes=[],
                    )
                )

            failure_analysis = ctx.state.failure_history[-1]
            fix = await generate_fix(
                failure_analysis,
                workflow_content,
                ctx.state.strategy,
                ctx.state.config,
                ctx.state.repository_context,
            )
            ctx.state.current_fix = fix
            return ApplyFix()
        except Exception as e:
            ctx.state.errors.append(f"Fix generation failed: {e}")
            return End(
                RemediationResult(
                    success=False,
                    iterations=ctx.state.iteration_count,
                    final_status="failure",
                    failure_history=ctx.state.failure_history,
                    applied_fixes=[],
                )
            )


@dataclass
class ApplyFix(BaseNode[RemediationState]):
    """Apply fix node."""

    async def run(
        self, ctx: GraphRunContext[RemediationState]
    ) -> MonitorPipeline | End[RemediationResult]:
        if (
            not ctx.state.config
            or not ctx.state.repository_context
            or not ctx.state.current_fix
            or not ctx.state.branch_name
        ):
            ctx.state.errors.append("Missing required state for fix application")
            return End(
                RemediationResult(
                    success=False,
                    iterations=ctx.state.iteration_count,
                    final_status="failure",
                    failure_history=ctx.state.failure_history,
                    applied_fixes=[],
                )
            )

        try:
            applied = await apply_fix_to_repository(
                ctx.state.config,
                ctx.state.repository_context.full_name,
                ctx.state.branch_name,
                ctx.state.current_fix,
                ctx.state.workflow_path,
            )

            if not applied:
                ctx.state.errors.append("Failed to apply fix")
                return End(
                    RemediationResult(
                        success=False,
                        iterations=ctx.state.iteration_count,
                        final_status="failure",
                        failure_history=ctx.state.failure_history,
                        applied_fixes=[ctx.state.current_fix] if ctx.state.current_fix else [],
                    )
                )

            ctx.state.applied_fixes.append(ctx.state.current_fix)
            ctx.state.run_id = None

            wait_time = calculate_wait_time(ctx.state.repository_context, ctx.state.iteration_count)
            await asyncio.sleep(wait_time)

            return MonitorPipeline()
        except Exception as e:
            ctx.state.errors.append(f"Fix application failed: {e}")
            return End(
                RemediationResult(
                    success=False,
                    iterations=ctx.state.iteration_count,
                    final_status="failure",
                    failure_history=ctx.state.failure_history,
                    applied_fixes=[],
                )
            )


def create_remediation_graph() -> Graph[RemediationState]:
    """Create remediation graph for pipeline failure remediation."""
    return Graph(
        nodes=(
            MonitorPipeline,
            CheckStatus,
            DetectFailure,
            AnalyzeFailure,
            GenerateFix,
            ApplyFix,
        ),
        state_type=RemediationState,
    )

