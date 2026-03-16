"""Tests for the QueryProcessor module."""

from src.processor import QueryProcessor


def test_preprocess_lowercases_input() -> None:
    """Verify that preprocessing lowercases text."""
    processor = QueryProcessor()
    result = processor.preprocess("HOLA MUNDO")
    assert result == "hola mundo"


def test_preprocess_removes_punctuation() -> None:
    """Verify that preprocessing strips punctuation characters."""
    processor = QueryProcessor()
    result = processor.preprocess("¿Qué precio tiene?")
    assert "¿" not in result
    assert "?" not in result


def test_preprocess_normalizes_accents() -> None:
    """Verify that accented characters are normalized to ASCII."""
    processor = QueryProcessor()
    result = processor.preprocess("información según garantía")
    assert result == "informacion segun garantia"


def test_preprocess_normalizes_whitespace() -> None:
    """Verify that multiple spaces are collapsed into one."""
    processor = QueryProcessor()
    result = processor.preprocess("  hola    mundo  ")
    assert result == "hola mundo"


def test_tokenize_removes_stopwords() -> None:
    """Verify that Spanish stopwords are filtered out."""
    processor = QueryProcessor()
    tokens = processor.tokenize("que laptops tienen para mi")
    assert "que" not in tokens
    assert "para" not in tokens
    assert "mi" not in tokens


def test_tokenize_removes_short_tokens() -> None:
    """Verify that single-character tokens are removed."""
    processor = QueryProcessor()
    tokens = processor.tokenize("a b c laptop d")
    assert "a" not in tokens
    assert "laptop" in tokens


def test_extract_keywords_full_pipeline() -> None:
    """Verify the full keyword extraction pipeline."""
    processor = QueryProcessor()
    keywords = processor.extract_keywords("¿Cuánto cuesta una laptop?")
    assert "cuanto" in keywords
    assert "cuesta" in keywords
    assert "laptop" in keywords


def test_process_returns_expected_structure() -> None:
    """Verify that process returns a dict with all expected keys."""
    processor = QueryProcessor()
    result = processor.process("Hola, quiero una laptop")
    assert "original" in result
    assert "cleaned" in result
    assert "tokens" in result
    assert "keywords" in result
    assert result["original"] == "Hola, quiero una laptop"
