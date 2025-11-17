"""Progress message formatting utilities."""

from ..models.result import ProgressUpdate


def format_progress_message(update: ProgressUpdate) -> str:
    """Format human-readable progress message."""
    percentage = int((update.current / update.total) * 100) if update.total > 0 else 0
    status_icons = {
        "analyzing": "🔍",
        "strategizing": "📋",
        "executing": "⚙️",
        "remediating": "🔧",
        "complete": "✅",
        "error": "❌",
    }
    icon = status_icons.get(update.status, "⏳")
    return f"{icon} [{update.current}/{update.total}] ({percentage}%) {update.repository}: {update.message}"

