"""JSON output formatter."""

import json
from typing import Any

from ..models.result import ExecutionSummary


def format_json_summary(summary: ExecutionSummary) -> str:
    """Format complete execution summary as JSON."""
    def serialize_value(value: Any) -> Any:
        """Recursively serialize values for JSON."""
        if isinstance(value, dict):
            return {k: serialize_value(v) for k, v in value.items()}
        elif isinstance(value, list):
            return [serialize_value(item) for item in value]
        elif hasattr(value, "model_dump"):
            return serialize_value(value.model_dump())
        elif hasattr(value, "isoformat"):
            return value.isoformat()
        else:
            return value

    summary_dict = serialize_value(summary.model_dump())
    return json.dumps(summary_dict, indent=2, default=str)

