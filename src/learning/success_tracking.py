"""Success rate tracking."""

from typing import Optional

from ..models.learning import SuccessStatistics
from .storage import FileStorageBackend, StorageBackend


class SuccessTracker:
    """Track success rates by repository type."""

    def __init__(self, backend: Optional[StorageBackend] = None):
        """Initialize success tracker."""
        self.backend = backend or FileStorageBackend()

    def record_success(
        self, repository_type: str, scanner_type: str, iterations: int = 0
    ) -> None:
        """Record successful integration."""
        stats = self.get_statistics(repository_type, scanner_type)
        if not stats:
            stats = SuccessStatistics(
                repository_type=repository_type,
                scanner_type=scanner_type,
                total_attempts=0,
                successful=0,
                failed=0,
                success_rate=0.0,
                average_iterations=0.0,
            )

        stats.total_attempts += 1
        stats.successful += 1
        stats.success_rate = stats.successful / stats.total_attempts

        total_iterations = stats.average_iterations * (stats.total_attempts - 1) + iterations
        stats.average_iterations = total_iterations / stats.total_attempts

        self.backend.save_statistics(stats)

    def record_failure(
        self, repository_type: str, scanner_type: str, error: str, iterations: int = 0
    ) -> None:
        """Record failed integration."""
        stats = self.get_statistics(repository_type, scanner_type)
        if not stats:
            stats = SuccessStatistics(
                repository_type=repository_type,
                scanner_type=scanner_type,
                total_attempts=0,
                successful=0,
                failed=0,
                success_rate=0.0,
                average_iterations=0.0,
            )

        stats.total_attempts += 1
        stats.failed += 1
        stats.success_rate = stats.successful / stats.total_attempts

        total_iterations = stats.average_iterations * (stats.total_attempts - 1) + iterations
        stats.average_iterations = total_iterations / stats.total_attempts

        self.backend.save_statistics(stats)

    def get_success_rate(self, repository_type: str, scanner_type: str) -> float:
        """Get success rate for repository type and scanner type."""
        stats = self.get_statistics(repository_type, scanner_type)
        return stats.success_rate if stats else 0.0

    def get_statistics(
        self, repository_type: str, scanner_type: str
    ) -> Optional[SuccessStatistics]:
        """Get statistics for repository type and scanner type."""
        return self.backend.get_statistics(repository_type, scanner_type)

    def get_all_statistics(self) -> list[SuccessStatistics]:
        """Get all statistics."""
        return self.backend.list_all_statistics()

