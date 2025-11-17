"""Success rate tracking."""

from typing import Optional, Any

from ..models.learning import SuccessStatistics
from .storage import create_file_storage_backend


def record_success(
    repository_type: str,
    scanner_type: str,
    backend: Optional[dict[str, Any]] = None,
    iterations: int = 0,
) -> None:
    """Record successful integration."""
    storage = backend or create_file_storage_backend()
    stats = get_statistics(repository_type, scanner_type, backend)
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

    storage["save_statistics"](stats)


def record_failure(
    repository_type: str,
    scanner_type: str,
    error: str,
    backend: Optional[dict[str, Any]] = None,
    iterations: int = 0,
) -> None:
    """Record failed integration."""
    storage = backend or create_file_storage_backend()
    stats = get_statistics(repository_type, scanner_type, backend)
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

    storage["save_statistics"](stats)


def get_success_rate(
    repository_type: str,
    scanner_type: str,
    backend: Optional[dict[str, Any]] = None,
) -> float:
    """Get success rate for repository type and scanner type."""
    stats = get_statistics(repository_type, scanner_type, backend)
    return stats.success_rate if stats else 0.0


def get_statistics(
    repository_type: str,
    scanner_type: str,
    backend: Optional[dict[str, Any]] = None,
) -> Optional[SuccessStatistics]:
    """Get statistics for repository type and scanner type."""
    storage = backend or create_file_storage_backend()
    return storage["get_statistics"](repository_type, scanner_type)


def get_all_statistics(backend: Optional[dict[str, Any]] = None) -> list[SuccessStatistics]:
    """Get all statistics."""
    storage = backend or create_file_storage_backend()
    return storage["list_all_statistics"]()

