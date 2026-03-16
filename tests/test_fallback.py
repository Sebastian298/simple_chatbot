"""Tests for the FallbackHandler module."""

from src.fallback import FallbackHandler
from src.intents import IntentMatcher


def _get_fallback_handler() -> FallbackHandler:
    """Create a FallbackHandler with topics from the real knowledge base."""
    matcher = IntentMatcher()
    topics = matcher.get_available_topics()
    return FallbackHandler(topics)


def test_fallback_returns_message_with_topics() -> None:
    """Verify that the fallback response contains topic suggestions."""
    handler = _get_fallback_handler()
    response = handler.handle("algo totalmente fuera de contexto")
    assert "Lo siento" in response
    assert "•" in response


def test_fallback_limits_suggestions() -> None:
    """Verify that suggestions are limited to MAX_SUGGESTIONS."""
    handler = _get_fallback_handler()
    response = handler.handle("xyz abc")
    bullet_count = response.count("•")
    assert bullet_count <= handler.MAX_SUGGESTIONS


def test_fallback_suggests_relevant_topics() -> None:
    """Verify that keyword-related topics appear among suggestions."""
    handler = _get_fallback_handler()
    response = handler.handle("laptop precio barata")
    # Laptop or price related topics should rank high
    assert "Laptop" in response or "Precio" in response


def test_fallback_always_includes_call_to_action() -> None:
    """Verify that the fallback message ends with a question to the user."""
    handler = _get_fallback_handler()
    response = handler.handle("cualquier cosa")
    assert response.endswith("?")
