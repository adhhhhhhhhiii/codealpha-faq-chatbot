"""
matcher.py — turns a cleaned question into the best FAQ answer.

How it works, in plain words:

    1. Every FAQ question and every variation is cleaned with nlp.normalize.
    2. TF-IDF gives each of those strings a numeric vector
       (words that are rare across the corpus count more).
    3. The user's question is converted the same way.
    4. Cosine similarity compares the user vector with every FAQ vector.
       The highest score wins.
    5. If that score is at least THRESHOLD, we show the answer. Otherwise
       the bot admits it does not know and offers the three closest
       questions as suggestions.

THRESHOLD is the single place where the "how sure must we be" decision is
made. The tests in tests/test_matcher.py keep it honest.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from nlp import normalize, preprocess

# Minimum cosine similarity required to answer. Tuned by the tests:
# unrelated questions score at most 0.378, while the weakest accepted
# question (an exact stored FAQ) scores 0.410, so 0.40 sits in the gap.
THRESHOLD = 0.40

# How many suggestions to offer when the score is below THRESHOLD.
NUM_SUGGESTIONS = 3

# Questions longer than this are truncated before matching, so one
# pasted essay cannot slow the chat down.
MAX_QUERY_CHARS = 2000

# Short social messages are answered directly, without matching.
# Preprocessing splits phrases, so these are single tokens only.
GREETING_WORDS = {"hello", "hi", "hey", "greetings", "good", "morning", "evening"}
THANKS_WORDS = {"thanks", "thank", "appreciate"}
BYE_WORDS = {"bye", "goodbye", "quit", "exit"}

GREETING_REPLY = (
    "Hello. How may I help you with the CodeAlpha internship? "
    "Ask about eligibility, fees, certificates, deadlines or support."
)
THANKS_REPLY = "You are welcome. Is there anything else you would like to know?"
BYE_REPLY = "Goodbye. Thank you for contacting the CodeAlpha FAQ assistant."
EMPTY_REPLY = "Please type a question so I can look for an answer."
PUNCTUATION_REPLY = (
    "Your message contains no readable words. "
    "Please type a question in plain text."
)
UNKNOWN_REPLY = (
    "I do not know the answer to that question. "
    "Here are the three closest questions I can answer:"
)
LONG_REPLY = (
    "Your message is too long. Please send a shorter question "
    "(under 2000 characters)."
)


class FaqDataError(RuntimeError):
    """Raised when faqs.json is missing, broken or incomplete."""


def load_faqs(path: str | Path) -> list[dict[str, Any]]:
    """Read and validate faqs.json.

    Raises FaqDataError with a readable message instead of letting a
    JSONDecodeError reach the user.
    """
    faq_path = Path(path)
    if not faq_path.is_file():
        raise FaqDataError(
            f"FAQ file not found: {faq_path}. "
            "Make sure faqs.json sits next to main.py."
        )
    try:
        raw = faq_path.read_text(encoding="utf-8")
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise FaqDataError(
            f"FAQ file {faq_path.name} is not valid JSON: {exc}. "
            "Fix the file syntax and restart."
        ) from exc
    except OSError as exc:
        raise FaqDataError(f"Could not read {faq_path}: {exc}") from exc

    if not isinstance(data, list) or not data:
        raise FaqDataError(
            f"FAQ file {faq_path.name} must contain a non-empty JSON list."
        )

    for index, entry in enumerate(data, start=1):
        for field in ("id", "question", "variations", "answer"):
            if field not in entry:
                raise FaqDataError(
                    f"FAQ entry {index} in {faq_path.name} is missing "
                    f"the '{field}' field."
                )
    return data


class FaqMatcher:
    """Fits TF-IDF on the FAQ corpus and answers questions against it."""

    def __init__(self, faqs: list[dict[str, Any]]) -> None:
        if not faqs:
            raise FaqDataError("Cannot build a matcher from an empty FAQ list.")
        self.faqs = faqs

        # One training string per FAQ: the question plus its variations.
        # Cleaning first keeps the vectorizer simple and deterministic.
        documents = [
            normalize(entry["question"] + " " + " ".join(entry["variations"]))
            for entry in faqs
        ]
        # A FAQ whose text cleans to nothing would break the vectorizer.
        documents = [doc if doc else "empty" for doc in documents]

        self._vectorizer = TfidfVectorizer()
        self._vectors = self._vectorizer.fit_transform(documents)

    @classmethod
    def from_file(cls, path: str | Path) -> "FaqMatcher":
        """Build a matcher directly from a faqs.json path."""
        return cls(load_faqs(path))

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def match(self, query: str) -> dict[str, Any]:
        """Return a reply dictionary for the raw user query.

        Keys:
            kind      - greeting | thanks | bye | answer | unknown |
                        empty | punctuation | too_long
            reply     - the text to show as the bot message
            score     - cosine similarity, 0.0 when not applicable
            matched   - the FAQ question that matched, or ""
            suggestions - list of up to NUM_SUGGESTIONS questions
        """
        text = query.strip()

        if not text:
            return self._result("empty", EMPTY_REPLY)
        if len(text) > MAX_QUERY_CHARS:
            return self._result("too_long", LONG_REPLY)

        tokens = preprocess(text)
        if not tokens:
            # The message was only punctuation, numbers or single letters.
            return self._result("punctuation", PUNCTUATION_REPLY)

        # Social messages are handled before matching, because a short
        # "thanks" would otherwise score poorly against every FAQ.
        intent = self._detect_intent(tokens)
        if intent == "greeting":
            return self._result("greeting", GREETING_REPLY)
        if intent == "thanks":
            return self._result("thanks", THANKS_REPLY)
        if intent == "bye":
            return self._result("bye", BYE_REPLY)

        user_vector = self._vectorizer.transform([normalize(text)])
        scores = cosine_similarity(user_vector, self._vectors)[0]

        best_index = int(scores.argmax())
        best_score = float(scores[best_index])

        if best_score >= THRESHOLD:
            best = self.faqs[best_index]
            return {
                "kind": "answer",
                "reply": best["answer"],
                "score": round(best_score, 4),
                "matched": best["question"],
                "suggestions": [],
            }

        return {
            "kind": "unknown",
            "reply": UNKNOWN_REPLY,
            "score": round(best_score, 4),
            "matched": "",
            "suggestions": self._top_questions(scores, NUM_SUGGESTIONS),
        }

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _result(kind: str, reply: str) -> dict[str, Any]:
        return {
            "kind": kind,
            "reply": reply,
            "score": 0.0,
            "matched": "",
            "suggestions": [],
        }

    @staticmethod
    def _detect_intent(tokens: list[str]) -> str | None:
        """Classify short social messages from their cleaned tokens.

        The message must consist of social words only. That rule stops
        "can I get a refund if I quit" from being read as goodbye and
        "how do I thank my mentor" from being read as thanks.
        """
        words = set(tokens)
        social = GREETING_WORDS | THANKS_WORDS | BYE_WORDS
        if not words or not words <= social:
            return None
        if words & BYE_WORDS:
            return "bye"
        if words & THANKS_WORDS:
            return "thanks"
        if words & GREETING_WORDS:
            return "greeting"
        return None

    def _top_questions(self, scores: Any, count: int) -> list[str]:
        """Return the highest scoring FAQ questions, best first."""
        ranked = sorted(
            enumerate(scores),
            key=lambda pair: pair[1],
            reverse=True,
        )
        return [self.faqs[index]["question"] for index, _ in ranked[:count]]
