"""Intent matching engine for the chatbot.

Loads intents from the knowledge base and scores user input against
stored patterns using token-based similarity with synonym expansion.
"""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path

from src.processor import QueryProcessor


@dataclass
class IntentMatch:
    """Represents a matched intent with its confidence score."""

    tag: str
    confidence: float
    pattern: str


class IntentMatcher:
    """Scores user input against intent patterns and returns the best match.

    Uses token overlap with synonym expansion to compute a confidence
    score. An intent is returned only when the score exceeds the
    configured threshold.
    """

    DEFAULT_THRESHOLD: float = 0.30

    def __init__(
        self,
        knowledge_base_path: str | Path | None = None,
        threshold: float | None = None,
    ) -> None:
        """Load the knowledge base and prepare patterns for matching.

        Args:
            knowledge_base_path: Path to the knowledge_base.json file.
                Defaults to data/knowledge_base.json relative to project root.
            threshold: Minimum confidence score to accept a match.
        """
        if knowledge_base_path is None:
            knowledge_base_path = (
                Path(__file__).resolve().parent.parent / "data" / "knowledge_base.json"
            )

        with open(knowledge_base_path, encoding="utf-8") as fh:
            data = json.load(fh)

        self._intents: list[dict] = data["intents"]
        self._synonyms: dict[str, list[str]] = data.get("synonyms", {})
        self._threshold = threshold if threshold is not None else self.DEFAULT_THRESHOLD
        self._processor = QueryProcessor()

        # Pre-process all patterns at init time for fast matching
        self._processed_intents: list[dict] = []
        for intent in self._intents:
            processed_patterns: list[dict[str, str | list[str]]] = []
            for pattern in intent["patterns"]:
                tokens = self._processor.extract_keywords(pattern)
                expanded = self._expand_synonyms(tokens)
                processed_patterns.append({
                    "original": pattern,
                    "tokens": tokens,
                    "expanded": expanded,
                })
            self._processed_intents.append({
                "tag": intent["tag"],
                "display_name": intent.get("display_name", intent["tag"]),
                "patterns": processed_patterns,
                "responses": intent["responses"],
                "context_set": intent.get("context_set", ""),
            })

    def _expand_synonyms(self, tokens: list[str]) -> set[str]:
        """Expand tokens with their synonyms.

        Args:
            tokens: List of preprocessed tokens.

        Returns:
            Set of all tokens including synonym expansions.
        """
        expanded = set(tokens)
        for token in tokens:
            # Check if the token IS a synonym value
            for key, synonyms in self._synonyms.items():
                normalized_key = self._processor.preprocess(key)
                normalized_synonyms = [
                    self._processor.preprocess(s) for s in synonyms
                ]
                if token == normalized_key or token in normalized_synonyms:
                    expanded.add(normalized_key)
                    expanded.update(normalized_synonyms)
        return expanded

    def _compute_score(
        self, input_tokens: set[str], pattern_tokens: set[str]
    ) -> float:
        """Compute similarity score between input and pattern token sets.

        Uses a modified Jaccard coefficient that favors covering
        more of the pattern tokens (recall-weighted).

        Args:
            input_tokens: Expanded tokens from user input.
            pattern_tokens: Expanded tokens from a pattern.

        Returns:
            Similarity score between 0.0 and 1.0.
        """
        if not pattern_tokens or not input_tokens:
            return 0.0

        intersection = input_tokens & pattern_tokens
        if not intersection:
            return 0.0

        # Recall-weighted: how much of the pattern is covered
        recall = len(intersection) / len(pattern_tokens)
        # Precision: how much of the input is relevant
        precision = len(intersection) / len(input_tokens)

        # F1-like score, slightly weighted toward recall
        if recall + precision == 0:
            return 0.0
        score = (1.5 * precision * recall) / (0.5 * precision + recall)
        return score

    def match(self, user_input: str) -> IntentMatch | None:
        """Find the best matching intent for the given user input.

        Args:
            user_input: Raw user input string.

        Returns:
            An IntentMatch if confidence exceeds the threshold, else None.
        """
        input_tokens = self._processor.extract_keywords(user_input)
        input_expanded = self._expand_synonyms(input_tokens)

        best_match: IntentMatch | None = None
        best_score: float = 0.0

        for intent in self._processed_intents:
            for pattern in intent["patterns"]:
                pattern_expanded = set(pattern["expanded"])
                score = self._compute_score(input_expanded, pattern_expanded)

                if score > best_score:
                    best_score = score
                    best_match = IntentMatch(
                        tag=intent["tag"],
                        confidence=score,
                        pattern=pattern["original"],
                    )

        if best_match and best_match.confidence >= self._threshold:
            return best_match
        return None

    def get_response(self, tag: str) -> str:
        """Get a random response for the given intent tag.

        Args:
            tag: The intent tag identifier.

        Returns:
            A randomly selected response string.

        Raises:
            ValueError: If the tag is not found in the knowledge base.
        """
        for intent in self._processed_intents:
            if intent["tag"] == tag:
                return random.choice(intent["responses"])
        raise ValueError(f"Intent tag '{tag}' not found in knowledge base.")

    def get_context_for_tag(self, tag: str) -> str:
        """Get the context_set value for a given intent tag.

        Args:
            tag: The intent tag identifier.

        Returns:
            The context string to set, or empty string if none.
        """
        for intent in self._processed_intents:
            if intent["tag"] == tag:
                return intent.get("context_set", "")
        return ""

    def get_available_topics(self) -> list[dict[str, str]]:
        """Return the list of available topics with display names.

        Returns:
            List of dicts with 'tag' and 'display_name' keys.
        """
        # Exclude generic intents from topic suggestions
        excluded_tags = {"greeting", "farewell", "thanks"}
        return [
            {"tag": intent["tag"], "display_name": intent["display_name"]}
            for intent in self._processed_intents
            if intent["tag"] not in excluded_tags
        ]

    def get_topic_display_names(self) -> list[str]:
        """Return human-readable topic names for fallback suggestions.

        Returns:
            List of display name strings.
        """
        return [topic["display_name"] for topic in self.get_available_topics()]
