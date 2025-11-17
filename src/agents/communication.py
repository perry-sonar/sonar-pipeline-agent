"""Multi-agent communication infrastructure."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class AgentMessage:
    """Message between agents."""

    from_agent: str
    to_agent: str
    message: str
    context: dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class AgentConversation:
    """Track conversation history between agents."""

    messages: list[AgentMessage] = field(default_factory=list)
    max_depth: int = 10
    current_depth: int = 0

    def add_message(self, message: AgentMessage) -> None:
        """Add message to conversation."""
        self.messages.append(message)
        self.current_depth += 1

    def prevent_loops(self) -> bool:
        """Check if conversation depth exceeds max depth."""
        return self.current_depth >= self.max_depth

    def get_recent_messages(self, count: int = 5) -> list[AgentMessage]:
        """Get recent messages."""
        return self.messages[-count:] if len(self.messages) > count else self.messages

