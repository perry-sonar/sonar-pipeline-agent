"""Statistics calculation utilities."""

from typing import Any, Optional

from ..models.result import ExecutionStatistics, IntegrationResult, ExecutionResult, RemediationResult
from ..models.strategy import SonarQubeStrategy
from ..models.result import FailureType


def calculate_statistics(
    results: list[IntegrationResult],
    strategies: Optional[list[SonarQubeStrategy]] = None,
    execution_results: Optional[list[ExecutionResult]] = None,
    remediation_results: Optional[list[RemediationResult]] = None,
) -> ExecutionStatistics:
    """Calculate execution statistics."""
    stats = ExecutionStatistics()

    if not results:
        return stats

    successful = [r for r in results if r.success]
    failed = [r for r in results if not r.success]

    if strategies:
        scanner_counts: dict[str, int] = {}
        for strategy in strategies:
            scanner_type = strategy.scanner_type
            scanner_counts[scanner_type] = scanner_counts.get(scanner_type, 0) + 1
        stats.scanner_distribution = scanner_counts

    if remediation_results:
        total_iterations = sum(r.iterations for r in remediation_results)
        if remediation_results:
            stats.average_remediation_iterations = total_iterations / len(remediation_results)

        failure_type_counts: dict[str, int] = {}
        for result in remediation_results:
            for failure in result.failure_history:
                failure_type = failure.failure_type.value
                failure_type_counts[failure_type] = failure_type_counts.get(failure_type, 0) + 1
        stats.failure_type_distribution = failure_type_counts

    return stats

