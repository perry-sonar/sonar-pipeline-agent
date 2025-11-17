"""Thread-safe result aggregation."""

import threading
from datetime import datetime
from typing import Callable, Optional

from ..models.result import IntegrationResult, ExecutionSummary, ExecutionStatistics


def create_result_aggregator() -> tuple[Callable[[IntegrationResult], None], Callable[[], list[IntegrationResult]]]:
    """Create thread-safe result aggregator functions."""
    results: list[IntegrationResult] = []
    lock = threading.Lock()

    def add_result(result: IntegrationResult) -> None:
        """Add result to aggregator."""
        with lock:
            results.append(result)

    def get_results() -> list[IntegrationResult]:
        """Get all results."""
        with lock:
            return results.copy()

    return add_result, get_results


def create_summary_from_results(
    results: list[IntegrationResult],
    start_time: datetime,
    end_time: Optional[datetime] = None,
) -> ExecutionSummary:
    """Create execution summary from results."""
    successful = sum(1 for r in results if r.success)
    failed = sum(1 for r in results if not r.success)
    duration = (
        (end_time - start_time).total_seconds() if end_time and start_time else 0.0
    )

    return ExecutionSummary(
        total_repositories=len(results),
        successful=successful,
        failed=failed,
        skipped=0,
        results=results.copy(),
        start_time=start_time,
        end_time=end_time,
        duration_seconds=duration,
        statistics=ExecutionStatistics(),
    )

