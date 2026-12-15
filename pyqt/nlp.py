"""
nlp.py — text preprocessing for the FAQ chatbot.

This module is plain Python: it never imports PyQt6, so it can be tested
on its own with pytest.

Pipeline for a raw question such as "How much does the course cost?":

    1. lowercase            -> "how much does the course cost?"
    2. tokenize             -> ["how", "much", "does", "the", "course", "cost", "?"]
    3. remove punctuation   -> ["how", "much", "does", "the", "course", "cost"]
    4. remove stopwords     -> ["how", "much", "course", "cost"]
       ("what/when/where/how/who/which" are always kept because they
        carry the intent of the question)
    5. lemmatize            -> ["how", "much", "course", "cost"]

The cleaned tokens are what matcher.py turns into TF-IDF vectors.
"""

from __future__ import annotations

import string

import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize

# Words that must survive stopword removal: they carry the intent.
KEEP_WORDS = {"what", "when", "where", "how", "who", "which"}

# The three NLTK data packages this project needs, and where nltk looks
# for each one. Checked at import time so the error message is clear.
REQUIRED_DATA = {
    "punkt_tab": "tokenizers/punkt_tab",
    "stopwords": "corpora/stopwords",
    "wordnet": "corpora/wordnet",
}


class NltkDataError(RuntimeError):
    """Raised when required NLTK data cannot be found or downloaded."""


def _find_resource(path: str) -> bool:
    """Return True when an NLTK resource exists.

    Some packages are stored as a plain folder (stopwords) and some as a
    single zip file (wordnet), so both spellings are tried.
    """
    for candidate in (path, path + ".zip"):
        try:
            nltk.data.find(candidate)
        except LookupError:
            continue
        return True
    return False


def ensure_nltk_data() -> None:
    """Download any missing NLTK data.

    If the machine is offline and a package is missing, raise
    NltkDataError with instructions instead of failing later with a
    confusing LookupError deep inside a tokenizer call.
    """
    missing: list[str] = [
        name for name, path in REQUIRED_DATA.items() if not _find_resource(path)
    ]
    if not missing:
        return

    for name in missing:
        try:
            nltk.download(name, quiet=True)
        except Exception as exc:  # network failure while offline
            raise NltkDataError(
                "Missing NLTK data packages: "
                + ", ".join(missing)
                + ". The automatic download failed ("
                + str(exc)
                + "). Connect to the internet once and run: "
                + "python -m nltk.downloader "
                + " ".join(missing)
            ) from exc

    # Re-check: download() can silently fail when the machine is offline.
    still_missing: list[str] = [
        name for name, path in REQUIRED_DATA.items() if not _find_resource(path)
    ]
    if still_missing:
        raise NltkDataError(
            "Missing NLTK data packages: "
            + ", ".join(still_missing)
            + ". They could not be downloaded. Connect to the internet once "
            "and run: python -m nltk.downloader "
            + " ".join(still_missing)
        )


# Download once when the module is imported, so every later call is safe.
ensure_nltk_data()

_LEMMATIZER = WordNetLemmatizer()
_STOPWORDS = set(stopwords.words("english"))
# Stopword removal would delete the question words, so put them back.
_STOPWORDS -= KEEP_WORDS


def preprocess(text: str) -> list[str]:
    """Clean one raw string and return the list of meaningful tokens."""
    lowered = text.lower()
    tokens = word_tokenize(lowered)
    cleaned: list[str] = []
    for token in tokens:
        # Drop punctuation, numbers and single characters.
        if not token.isalpha() or len(token) < 2:
            continue
        if token in _STOPWORDS:
            continue
        cleaned.append(_LEMMATIZER.lemmatize(token))
    return cleaned


def normalize(text: str) -> str:
    """Return the cleaned tokens joined by spaces.

    This is the form that goes into the TF-IDF vectorizer, because
    vectorizers expect a single string rather than a token list.
    """
    return " ".join(preprocess(text))
