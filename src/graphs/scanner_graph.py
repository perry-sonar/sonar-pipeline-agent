"""Scanner graph for repository analysis workflow."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from pydantic_graph import BaseNode, End, Graph, GraphRunContext

from ..agents.scanner import analyze_repository
from ..models.config import AgentConfig
from ..models.repository import RepositoryContext, RepositoryInfo


@dataclass
class ScannerState:
    """State for scanner workflow."""

    repository_info: RepositoryInfo | None = None
    cloned_path: Path | None = None
    repository_context: RepositoryContext | None = None
    temp_dir: Path | None = None
    config: AgentConfig | None = None
    errors: list[str] = field(default_factory=list)


@dataclass
class CloneRepository(BaseNode[ScannerState]):
    """Clone repository node."""

    async def run(self, ctx: GraphRunContext[ScannerState]) -> AnalyzeRepository | End[RepositoryContext]:
        if not ctx.state.repository_info or not ctx.state.temp_dir:
            ctx.state.errors.append("Missing repository_info or temp_dir")
            return End(None)

        try:
            clone_path = ctx.state.temp_dir / ctx.state.repository_info.name
            ctx.state.cloned_path = clone_path
            return AnalyzeRepository()
        except Exception as e:
            ctx.state.errors.append(f"Failed to prepare clone: {e}")
            return End(None)


@dataclass
class AnalyzeRepository(BaseNode[ScannerState]):
    """Analyze repository node."""

    async def run(self, ctx: GraphRunContext[ScannerState]) -> End[RepositoryContext]:
        if not ctx.state.repository_info or not ctx.state.cloned_path or not ctx.state.temp_dir:
            ctx.state.errors.append("Missing required state for analysis")
            return End(None)

        try:
            context = await analyze_repository(
                ctx.state.repository_info,
                ctx.state.cloned_path,
                ctx.state.temp_dir,
                config=ctx.state.config,
            )
            ctx.state.repository_context = context
            return End(context)
        except Exception as e:
            ctx.state.errors.append(f"Analysis failed: {e}")
            return End(None)


def create_scanner_graph() -> Graph[ScannerState]:
    """Create scanner graph for repository analysis."""
    return Graph(nodes=(CloneRepository, AnalyzeRepository), state_type=ScannerState)

