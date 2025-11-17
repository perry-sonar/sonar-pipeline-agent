"""Logging configuration and utilities."""

import logging
import sys
from typing import Optional


def setup_logging(verbose: bool = False, log_level: Optional[str] = None) -> None:
    """Configure logging for the application.
    
    Args:
        verbose: Enable verbose logging (DEBUG level)
        log_level: Explicit log level (DEBUG, INFO, WARNING, ERROR)
    """
    if log_level:
        level = getattr(logging, log_level.upper(), logging.INFO)
    elif verbose:
        level = logging.DEBUG
    else:
        level = logging.INFO
    
    format_string = "%(asctime)s [%(levelname)8s] %(name)s: %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"
    
    logging.basicConfig(
        level=level,
        format=format_string,
        datefmt=date_format,
        stream=sys.stderr,
    )
    
    logger = logging.getLogger(__name__)
    logger.debug(f"Logging configured at level {logging.getLevelName(level)}")


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance for a module.
    
    Args:
        name: Module name (typically __name__)
    
    Returns:
        Logger instance
    """
    return logging.getLogger(name)

