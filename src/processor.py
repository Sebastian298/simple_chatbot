"""Query processing module for text normalization and tokenization."""

import re
import string

from unidecode import unidecode

# Common Spanish stopwords to filter out during tokenization
SPANISH_STOPWORDS: set[str] = {
    "a", "al", "algo", "algunas", "algunos", "ante", "antes",
    "como", "con", "contra", "cual", "cuando", "de", "del",
    "desde", "donde", "durante", "e", "el", "ella", "ellas",
    "ellos", "en", "entre", "era", "esa", "esas", "ese",
    "eso", "esos", "esta", "estas", "este", "esto", "estos",
    "fue", "ha", "hasta", "hay", "la", "las", "le", "les",
    "lo", "los", "mas", "me", "mi", "muy", "nada", "ni",
    "no", "nos", "o", "otra", "otras", "otro", "otros",
    "para", "pero", "por", "que", "quien", "se", "ser",
    "si", "sin", "sobre", "somos", "son", "su", "sus",
    "tan", "te", "ti", "tiene", "toda", "todas", "todo",
    "todos", "tu", "tus", "un", "una", "unas", "uno",
    "unos", "usted", "ustedes", "y", "ya", "yo",
}


class QueryProcessor:
    """Handles text preprocessing, tokenization, and keyword extraction.

    Provides a pipeline to normalize Spanish text input by lowercasing,
    removing punctuation, normalizing accents, and filtering stopwords.
    """

    def __init__(self) -> None:
        """Initialize the query processor."""
        self._stopwords = SPANISH_STOPWORDS

    def preprocess(self, text: str) -> str:
        """Lowercase, remove punctuation, and normalize accents.

        Args:
            text: Raw user input string.

        Returns:
            Cleaned and normalized text.
        """
        text = text.lower().strip()
        text = unidecode(text)
        text = text.translate(str.maketrans("", "", string.punctuation))
        text = re.sub(r"\s+", " ", text).strip()
        return text

    def tokenize(self, text: str) -> list[str]:
        """Split preprocessed text into tokens, removing stopwords.

        Args:
            text: Preprocessed text string.

        Returns:
            List of meaningful tokens.
        """
        tokens = text.split()
        return [t for t in tokens if t not in self._stopwords and len(t) > 1]

    def extract_keywords(self, text: str) -> list[str]:
        """Extract keywords from raw text through the full preprocessing pipeline.

        Args:
            text: Raw user input.

        Returns:
            List of meaningful keywords.
        """
        cleaned = self.preprocess(text)
        return self.tokenize(cleaned)

    def process(self, user_input: str) -> dict[str, str | list[str]]:
        """Run the full processing pipeline on user input.

        Args:
            user_input: Raw user input string.

        Returns:
            Dictionary with keys: original, cleaned, tokens, keywords.
        """
        cleaned = self.preprocess(user_input)
        tokens = self.tokenize(cleaned)
        return {
            "original": user_input,
            "cleaned": cleaned,
            "tokens": tokens,
            "keywords": tokens,
        }
