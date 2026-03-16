"""Tests for the IntentMatcher module."""

from src.intents import IntentMatcher


def test_matcher_loads_intents() -> None:
    """Verify that the matcher loads intents from the knowledge base."""
    matcher = IntentMatcher()
    topics = matcher.get_available_topics()
    assert len(topics) > 0


def test_match_greeting() -> None:
    """Verify that a greeting input matches the greeting intent."""
    matcher = IntentMatcher()
    result = matcher.match("hola")
    assert result is not None
    assert result.tag == "greeting"
    assert result.confidence > 0


def test_match_laptop_query() -> None:
    """Verify that a laptop-related query matches laptop_info intent."""
    matcher = IntentMatcher()
    result = matcher.match("¿Qué laptops tienen disponibles?")
    assert result is not None
    assert result.tag == "laptop_info"


def test_match_warranty_query() -> None:
    """Verify that a warranty question matches warranty_info intent."""
    matcher = IntentMatcher()
    result = matcher.match("¿Cuál es la política de garantía?")
    assert result is not None
    assert result.tag == "warranty_info"


def test_no_match_for_irrelevant_input() -> None:
    """Verify that completely irrelevant input returns None."""
    matcher = IntentMatcher()
    result = matcher.match("receta de pastel de chocolate con fresas")
    assert result is None


def test_get_response_returns_string() -> None:
    """Verify that get_response returns a non-empty string."""
    matcher = IntentMatcher()
    response = matcher.get_response("greeting")
    assert isinstance(response, str)
    assert len(response) > 0


def test_get_response_raises_for_invalid_tag() -> None:
    """Verify that get_response raises ValueError for unknown tags."""
    matcher = IntentMatcher()
    try:
        matcher.get_response("nonexistent_tag")
        assert False, "Should have raised ValueError"
    except ValueError:
        pass


def test_get_available_topics_excludes_generic() -> None:
    """Verify that generic intents (greeting, farewell, thanks) are excluded."""
    matcher = IntentMatcher()
    topics = matcher.get_available_topics()
    tags = [t["tag"] for t in topics]
    assert "greeting" not in tags
    assert "farewell" not in tags
    assert "thanks" not in tags


def test_get_topic_display_names() -> None:
    """Verify that topic display names are non-empty strings."""
    matcher = IntentMatcher()
    names = matcher.get_topic_display_names()
    assert len(names) > 0
    assert all(isinstance(n, str) and len(n) > 0 for n in names)


def test_match_payment_query() -> None:
    """Verify that a payment-related query matches payment_methods intent."""
    matcher = IntentMatcher()
    result = matcher.match("¿Qué métodos de pago aceptan?")
    assert result is not None
    assert result.tag == "payment_methods"


def test_match_promotion_query() -> None:
    """Verify that a promotions query matches promotions intent."""
    matcher = IntentMatcher()
    result = matcher.match("descuentos y promociones disponibles")
    assert result is not None
    assert result.tag == "promotions"
