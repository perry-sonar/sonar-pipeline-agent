"""Strategy graph for SonarQube integration strategy creation."""

from __future__ import annotations

from dataclasses import dataclass, field

from pydantic_graph import BaseNode, End, Graph, GraphRunContext

from ..agents.strategist import create_strategy
from ..models.config import AgentConfig
from ..models.repository import RepositoryContext
from ..models.strategy import ExpertResponse, SonarQubeStrategy
from ..tools.project_key_generation import generate_project_key
from ..tools.scanner_selection import select_scanner
from ..tools.sonarqube_project import ensure_project_exists


@dataclass
class StrategistState:
    """State for strategist workflow."""

    repository_context: RepositoryContext | None = None
    strategy: SonarQubeStrategy | None = None
    expert_consultations: list[ExpertResponse] = field(default_factory=list)
    confidence_threshold: float = 0.7
    config: AgentConfig | None = None
    errors: list[str] = field(default_factory=list)


@dataclass
class AnalyzeContext(BaseNode[StrategistState]):
    """Analyze repository context node."""

    async def run(
        self, ctx: GraphRunContext[StrategistState]
    ) -> SelectScanner | End[SonarQubeStrategy]:
        if not ctx.state.repository_context or not ctx.state.config:
            ctx.state.errors.append("Missing repository_context or config")
            return End(None)

        return SelectScanner()


@dataclass
class SelectScanner(BaseNode[StrategistState]):
    """Select scanner node."""

    async def run(
        self, ctx: GraphRunContext[StrategistState]
    ) -> GenerateProjectKey | End[SonarQubeStrategy]:
        if not ctx.state.repository_context:
            ctx.state.errors.append("Missing repository_context")
            return End(None)

        scanner = select_scanner(ctx.state.repository_context)
        return GenerateProjectKey()


@dataclass
class GenerateProjectKey(BaseNode[StrategistState]):
    """Generate project key node."""

    async def run(
        self, ctx: GraphRunContext[StrategistState]
    ) -> CreateStrategy | End[SonarQubeStrategy]:
        if not ctx.state.repository_context or not ctx.state.config:
            ctx.state.errors.append("Missing repository_context or config")
            return End(None)

        project_key = generate_project_key(
            ctx.state.repository_context.name,
            ctx.state.config.sonar_organization,
            ctx.state.repository_context.project_structure,
        )
        return CreateStrategy()


@dataclass
class CreateStrategy(BaseNode[StrategistState]):
    """Create strategy node."""

    async def run(
        self, ctx: GraphRunContext[StrategistState]
    ) -> ConsultExpert | EnsureProject | End[SonarQubeStrategy]:
        if not ctx.state.repository_context or not ctx.state.config:
            ctx.state.errors.append("Missing repository_context or config")
            return End(None)

        try:
            strategy = await create_strategy(
                ctx.state.repository_context,
                ctx.state.config,
                force_expert_consultation=False,
            )
            ctx.state.strategy = strategy

            if strategy.confidence_score < ctx.state.confidence_threshold:
                return ConsultExpert()

            return EnsureProject()
        except Exception as e:
            ctx.state.errors.append(f"Strategy creation failed: {e}")
            return End(None)


@dataclass
class ConsultExpert(BaseNode[StrategistState]):
    """Consult Expert Agent node."""

    async def run(
        self, ctx: GraphRunContext[StrategistState]
    ) -> EnsureProject | End[SonarQubeStrategy]:
        if not ctx.state.strategy or not ctx.state.repository_context or not ctx.state.config:
            ctx.state.errors.append("Missing strategy, repository_context, or config")
            return End(None)

        try:
            from ..agents.expert import consult_expert

            expert_response = await consult_expert(
                f"Review strategy for {ctx.state.repository_context.full_name}: "
                f"{ctx.state.strategy.scanner_type}. Provide recommendations.",
                ctx.state.config,
                ctx.state.repository_context,
            )
            ctx.state.expert_consultations.append(expert_response)
            ctx.state.strategy.expert_consultations.append(expert_response)

            return EnsureProject()
        except Exception as e:
            ctx.state.errors.append(f"Expert consultation failed: {e}")
            return EnsureProject()


@dataclass
class EnsureProject(BaseNode[StrategistState]):
    """Ensure SonarQube project exists node."""

    async def run(
        self, ctx: GraphRunContext[StrategistState]
    ) -> End[SonarQubeStrategy]:
        if not ctx.state.strategy or not ctx.state.repository_context or not ctx.state.config:
            ctx.state.errors.append("Missing strategy, repository_context, or config")
            return End(None)

        try:
            await ensure_project_exists(
                ctx.state.strategy,
                ctx.state.repository_context,
                ctx.state.config,
            )
            return End(ctx.state.strategy)
        except Exception as e:
            ctx.state.errors.append(f"Project creation failed: {e}")
            return End(ctx.state.strategy)


def create_strategy_graph() -> Graph[StrategistState]:
    """Create strategy graph for integration strategy creation."""
    return Graph(
        nodes=(
            AnalyzeContext,
            SelectScanner,
            GenerateProjectKey,
            CreateStrategy,
            ConsultExpert,
            EnsureProject,
        ),
        state_type=StrategistState,
    )

