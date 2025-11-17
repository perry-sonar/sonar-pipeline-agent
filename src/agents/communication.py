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


def add_message(conversation: AgentConversation, message: AgentMessage) -> None:
    """Add message to conversation."""
    conversation.messages.append(message)
    conversation.current_depth += 1


def prevent_loops(conversation: AgentConversation) -> bool:
    """Check if conversation depth exceeds max depth."""
    return conversation.current_depth >= conversation.max_depth


def get_recent_messages(conversation: AgentConversation, count: int = 5) -> list[AgentMessage]:
    """Get recent messages."""
    return conversation.messages[-count:] if len(conversation.messages) > count else conversation.messages

