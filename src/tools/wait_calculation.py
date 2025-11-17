"""Wait time calculation tools."""

from ..models.repository import RepositoryContext


def calculate_wait_time(
    context: RepositoryContext | None,
    iteration: int,
    base_wait: int = 30,
) -> int:
    """Calculate adaptive wait time."""
    wait_time = base_wait

    if context:
        if context.project_structure == "monorepo":
            wait_time += 60
        elif context.project_structure == "multi-module":
            wait_time += 30

        build_systems = len(context.build_systems)
        if build_systems > 1:
            wait_time += build_systems * 15

    wait_time += iteration * 10

    return min(wait_time, 300)

