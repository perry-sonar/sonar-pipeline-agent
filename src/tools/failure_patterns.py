"""Common failure patterns for SonarQube integration."""

import re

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

