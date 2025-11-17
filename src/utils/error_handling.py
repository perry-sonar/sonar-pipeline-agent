"""Error handling utilities for parallel execution."""

import logging
from typing import Any

from ..models.result import IntegrationResult

logger = logging.getLogger(__name__)


def handle_parallel_error(repository: str, error: Exception) -> IntegrationResult:
    """Handle error in parallel execution and create error result."""
    error_message = str(error)
    logger.error(f"Error processing {repository}: {error_message}", exc_info=True)
    return IntegrationResult(
        repository=repository,
        success=False,
        errors=[error_message],
        pr_url=None,
    )

