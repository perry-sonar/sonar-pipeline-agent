"""Template similarity calculation."""

from ..models.repository import RepositoryContext


def calculate_similarity(
    context1: RepositoryContext, context2: RepositoryContext
) -> float:
    """Calculate similarity between two repository contexts."""
    score = 0.0
    total_weight = 0.0

    languages_weight = 0.3
    build_systems_weight = 0.3
    project_structure_weight = 0.2
    dependencies_weight = 0.2

    languages1 = set(context1.languages)
    languages2 = set(context2.languages)
    if languages1 or languages2:
        languages_overlap = len(languages1 & languages2)
        languages_union = len(languages1 | languages2)
        languages_score = (
            languages_overlap / languages_union if languages_union > 0 else 0.0
        )
        score += languages_score * languages_weight
        total_weight += languages_weight

    build_systems1 = set(context1.build_systems)
    build_systems2 = set(context2.build_systems)
    if build_systems1 or build_systems2:
        build_overlap = len(build_systems1 & build_systems2)
        build_union = len(build_systems1 | build_systems2)
        build_score = build_overlap / build_union if build_union > 0 else 0.0
        score += build_score * build_systems_weight
        total_weight += build_systems_weight

    if context1.project_structure == context2.project_structure:
        score += project_structure_weight
        total_weight += project_structure_weight
    else:
        total_weight += project_structure_weight

    deps1 = set(context1.dependencies.keys())
    deps2 = set(context2.dependencies.keys())
    if deps1 or deps2:
        deps_overlap = len(deps1 & deps2)
        deps_union = len(deps1 | deps2)
        deps_score = deps_overlap / deps_union if deps_union > 0 else 0.0
        score += deps_score * dependencies_weight
        total_weight += dependencies_weight

    if total_weight == 0.0:
        return 0.0

    return score / total_weight if total_weight > 0 else 0.0

