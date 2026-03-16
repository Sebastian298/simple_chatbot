"""Conversation context management for tracking dialogue state."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Exchange:
    """Represents a single user-bot exchange in the conversation."""

    user_message: str
    bot_message: str
    intent_tag: str | None = None


class ConversationContext:
    """Manages conversation context and history.

    Tracks the active topic context so follow-up questions can be
    resolved within the same domain, and maintains a rolling history
    of exchanges for display and context-aware responses.
    """

    MAX_HISTORY: int = 50

    def __init__(self) -> None:
        """Initialize an empty conversation context."""
        self._history: list[Exchange] = []
        self._active_context: str | None = None

    def add_exchange(
        self,
        user_msg: str,
        bot_msg: str,
        intent_tag: str | None = None,
    ) -> None:
        """Record a new exchange and update context.

        Args:
            user_msg: The user's message.
            bot_msg: The bot's response.
            intent_tag: The matched intent tag, if any.
        """
        exchange = Exchange(
            user_message=user_msg,
            bot_message=bot_msg,
            intent_tag=intent_tag,
        )
        self._history.append(exchange)

        # Keep history within the limit
        if len(self._history) > self.MAX_HISTORY:
            self._history = self._history[-self.MAX_HISTORY :]

    def get_active_context(self) -> str | None:
        """Return the current active conversation context tag.

        Returns:
            The active context tag or None if no context is set.
        """
        return self._active_context

    def set_context(self, tag: str) -> None:
        """Set the active conversation context.

        Args:
            tag: The intent tag to set as active context.
        """
        if tag:
            self._active_context = tag

    def clear_context(self) -> None:
        """Clear the active context."""
        self._active_context = None

    def get_history(self) -> list[dict[str, str | None]]:
        """Return the conversation history as a list of dictionaries.

        Returns:
            List of exchange dictionaries with user_message, bot_message,
            and intent_tag keys.
        """
        return [
            {
                "user_message": ex.user_message,
                "bot_message": ex.bot_message,
                "intent_tag": ex.intent_tag,
            }
            for ex in self._history
        ]

    def clear_history(self) -> None:
        """Clear both the conversation history and active context."""
        self._history.clear()
        self._active_context = None

    @property
    def history_length(self) -> int:
        """Return the number of exchanges in history."""
        return len(self._history)
