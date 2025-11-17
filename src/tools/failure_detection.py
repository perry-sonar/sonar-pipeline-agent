"""Failure detection tools."""

import re
from ..models.result import FailureType


PATTERN_SECRET_MISSING = re.compile(
    r"(?i)(SONAR_TOKEN|secret.*not.*found|secret.*missing|required.*secret)"
)
PATTERN_INVALID_PROJECT_KEY = re.compile(
    r"(?i)(invalid.*project.*key|project.*key.*not.*found|project.*does.*not.*exist)"
)
PATTERN_INVALID_ORG = re.compile(
    r"(?i)(invalid.*organization|organization.*not.*found|org.*does.*not.*exist)"
)
PATTERN_SCANNER_NOT_FOUND = re.compile(
    r"(?i)(scanner.*not.*found|command.*not.*found|executable.*not.*found)"
)
PATTERN_AUTH_ERROR = re.compile(
    r"(?i)(authentication.*failed|unauthorized|invalid.*token|401|403)"
)
PATTERN_NETWORK_ERROR = re.compile(
    r"(?i)(network.*error|connection.*failed|timeout|dns.*error|502|503|504)"
)


def is_sonarqube_related_failure(logs: str) -> bool:
    """Check if failure is SonarQube-related."""
    sonarqube_patterns = [
        PATTERN_SECRET_MISSING,
        PATTERN_INVALID_PROJECT_KEY,
        PATTERN_INVALID_ORG,
        PATTERN_SCANNER_NOT_FOUND,
        PATTERN_AUTH_ERROR,
        r"(?i)sonar",
        r"(?i)sonarqube",
        r"(?i)sonarcloud",
    ]
    return any(pattern.search(logs) for pattern in sonarqube_patterns)


def detect_failure_type(logs: str, job_name: str = "") -> FailureType:
    """Detect failure type from logs."""
    if PATTERN_SECRET_MISSING.search(logs):
        return FailureType.SECRET_MISSING
    if PATTERN_INVALID_PROJECT_KEY.search(logs) or PATTERN_INVALID_ORG.search(logs):
        return FailureType.CONFIG_ERROR
    if PATTERN_SCANNER_NOT_FOUND.search(logs):
        return FailureType.SCANNER_ERROR
    if PATTERN_AUTH_ERROR.search(logs):
        return FailureType.AUTH_ERROR
    if PATTERN_NETWORK_ERROR.search(logs):
        return FailureType.NETWORK_ERROR
    return FailureType.UNKNOWN

