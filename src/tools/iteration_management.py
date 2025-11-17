"""Iteration management tools."""

from ..models.repository import RemediationState


def should_continue_remediation(state: RemediationState) -> bool:
    """Check if remediation should continue."""
    if state.iteration_count >= state.max_iterations:
        return False

    if len(state.failure_history) >= 3:
        recent_failures = state.failure_history[-3:]
        if all(
            f.failure_type == recent_failures[0].failure_type
            for f in recent_failures
        ):
            return False

    return True

