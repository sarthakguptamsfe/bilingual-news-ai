"""
Conversation management for multi-turn interactions.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Dict, Any


@dataclass
class Message:
    """A single message in the conversation."""
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    language: str = "en"
    audio_data: Optional[bytes] = None
    metadata: Dict = field(default_factory=dict)


class ConversationManager:
    """
    Manages conversation history and context.
    """

    def __init__(self, max_history: int = 20):
        self.messages: List[Message] = []
        self.max_history = max_history
        self._context: Dict = {}

    def add_user_message(
        self,
        content: str,
        language: str = "en",
        audio_data: Optional[bytes] = None
    ) -> Message:
        """Add a user message to the conversation."""
        message = Message(
            role="user",
            content=content,
            language=language,
            audio_data=audio_data
        )
        self.messages.append(message)
        self._trim_history()
        return message

    def add_assistant_message(
        self,
        content: str,
        language: str = "en",
        metadata: Optional[dict] = None
    ) -> Message:
        """Add an assistant message to the conversation."""
        message = Message(
            role="assistant",
            content=content,
            language=language,
            metadata=metadata or {}
        )
        self.messages.append(message)
        self._trim_history()
        return message

    def get_history(self, n: Optional[int] = None) -> List[Message]:
        """Get conversation history."""
        if n is None:
            return self.messages
        return self.messages[-n:]

    def get_context_string(self, n: int = 5) -> str:
        """Get recent conversation as a string for context."""
        recent = self.get_history(n)
        lines = []
        for msg in recent:
            role = "User" if msg.role == "user" else "Assistant"
            lines.append(f"{role}: {msg.content}")
        return "\n".join(lines)

    def set_context(self, key: str, value: Any):
        """Set a context variable."""
        self._context[key] = value

    def get_context(self, key: str, default: Any = None) -> Any:
        """Get a context variable."""
        return self._context.get(key, default)

    def clear(self):
        """Clear conversation history."""
        self.messages = []
        self._context = {}

    def _trim_history(self):
        """Trim history to max size."""
        if len(self.messages) > self.max_history:
            self.messages = self.messages[-self.max_history:]

    @property
    def last_user_message(self) -> Optional[Message]:
        """Get the last user message."""
        for msg in reversed(self.messages):
            if msg.role == "user":
                return msg
        return None

    @property
    def last_assistant_message(self) -> Optional[Message]:
        """Get the last assistant message."""
        for msg in reversed(self.messages):
            if msg.role == "assistant":
                return msg
        return None
