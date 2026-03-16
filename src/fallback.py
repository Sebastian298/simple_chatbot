"""Fallback handler for unrecognized queries.

Provides friendly responses with topic suggestions based on keyword
similarity when the chatbot cannot match an intent.
"""

from __future__ import annotations

from src.processor import QueryProcessor


class FallbackHandler:
    """Handles unrecognized queries by suggesting related topics.

    Analyzes user input keywords and ranks available topics by relevance
    to suggest the closest matches instead of a generic error message.
    """

    MAX_SUGGESTIONS: int = 5

    def __init__(self, available_topics: list[dict[str, str]]) -> None:
        """Initialize with the list of available chatbot topics.

        Args:
            available_topics: List of dicts with 'tag' and 'display_name' keys.
        """
        self._topics = available_topics
        self._processor = QueryProcessor()

        # Pre-process topic tags and display names for keyword matching
        self._topic_keywords: list[dict[str, str | list[str]]] = []
        for topic in self._topics:
            tag_tokens = self._processor.extract_keywords(topic["tag"].replace("_", " "))
            name_tokens = self._processor.extract_keywords(topic["display_name"])
            all_keywords = list(set(tag_tokens + name_tokens))
            self._topic_keywords.append({
                "display_name": topic["display_name"],
                "keywords": all_keywords,
            })

    def _rank_topics(self, user_keywords: list[str]) -> list[str]:
        """Rank topics by keyword overlap with user input.

        Args:
            user_keywords: Preprocessed keywords from user input.

        Returns:
            List of topic display names sorted by relevance (best first).
        """
        user_set = set(user_keywords)
        scored: list[tuple[str, int]] = []

        for topic in self._topic_keywords:
            topic_set = set(topic["keywords"])
            overlap = len(user_set & topic_set)
            scored.append((topic["display_name"], overlap))

        # Sort by overlap descending, then alphabetically for ties
        scored.sort(key=lambda x: (-x[1], x[0]))
        return [name for name, _ in scored]

    def handle(self, user_input: str) -> str:
        """Generate a fallback response with topic suggestions.

        Analyzes the user input to suggest the most relevant topics.
        If no keyword overlap exists, returns all available topics.

        Args:
            user_input: The unrecognized user query.

        Returns:
            A friendly message listing suggested topics.
        """
        user_keywords = self._processor.extract_keywords(user_input)
        ranked_topics = self._rank_topics(user_keywords)

        suggestions = ranked_topics[: self.MAX_SUGGESTIONS]

        topic_list = "\n".join(f"  • {topic}" for topic in suggestions)

        return (
            "Lo siento, no tengo información sobre esa consulta. "
            "Soy el asistente virtual de CompuStore y puedo ayudarte "
            "con los siguientes temas:\n\n"
            f"{topic_list}\n\n"
            "¿Hay algo de esta lista en lo que pueda ayudarte?"
        )
