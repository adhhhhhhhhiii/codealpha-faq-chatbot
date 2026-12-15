"""
Tests for matcher.py — TF-IDF matching, thresholds and error handling.
"""

from __future__ import annotations

import json

import pytest

from matcher import (
    NUM_SUGGESTIONS,
    THRESHOLD,
    FaqDataError,
    FaqMatcher,
    load_faqs,
)


# ----------------------------------------------------------------------
# Exact questions
# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    "question",
    [
        "What is CodeAlpha?",
        "Who is eligible to apply?",
        "How do I apply for the internship?",
        "Is there a fee, and how much?",
        "How do I verify a certificate?",
        "How do I contact support?",
    ],
)
def test_exact_question_is_answered(matcher, question):
    result = matcher.match(question)
    assert result["kind"] == "answer"
    assert result["reply"].strip() != ""
    assert result["score"] >= THRESHOLD


def test_exact_question_reports_matched_faq(matcher):
    result = matcher.match("What is the refund policy?")
    assert result["matched"] == "What is the refund policy?"


# ----------------------------------------------------------------------
# Reworded questions (paraphrases must still clear the threshold)
# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    "question",
    [
        "how much money do I need to pay",
        "can I get a refund if I quit",
        "whats the email address for help",
        "where can an employer check if my certificate is real",
        "who can join the program",
        "where do I find my assignments",
    ],
)
def test_reworded_question_is_answered(matcher, question):
    result = matcher.match(question)
    assert result["kind"] == "answer", (
        f"{question!r} scored only {result['score']}, below {THRESHOLD}"
    )
    assert result["score"] >= THRESHOLD


# ----------------------------------------------------------------------
# Unrelated questions
# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    "question",
    [
        "what is the weather today",
        "who won the football match yesterday",
        "tell me a joke about programmers",
        "what is the capital of france",
    ],
)
def test_unrelated_question_is_not_answered(matcher, question):
    result = matcher.match(question)
    assert result["kind"] == "unknown"
    assert result["score"] < THRESHOLD


def test_unknown_reply_offers_three_suggestions(matcher):
    result = matcher.match("what is the weather today")
    assert len(result["suggestions"]) == NUM_SUGGESTIONS
    assert all(isinstance(item, str) for item in result["suggestions"])
    # The suggestions must come from the real FAQ list.
    known = {entry["question"] for entry in matcher.faqs}
    assert set(result["suggestions"]) <= known


# ----------------------------------------------------------------------
# Edge cases
# ----------------------------------------------------------------------
def test_empty_input(matcher):
    result = matcher.match("")
    assert result["kind"] == "empty"
    assert result["reply"]


def test_whitespace_only_input(matcher):
    assert matcher.match("     ")["kind"] == "empty"


def test_punctuation_only_input(matcher):
    result = matcher.match("!!! ??? ...")
    assert result["kind"] == "punctuation"


def test_very_long_input_is_rejected(matcher):
    result = matcher.match("why " * 2000)
    assert result["kind"] == "too_long"


def test_greeting(matcher):
    result = matcher.match("hello")
    assert result["kind"] == "greeting"
    assert "How may I help you" in result["reply"]


def test_thanks(matcher):
    assert matcher.match("thank you")["kind"] == "thanks"


def test_bye(matcher):
    assert matcher.match("bye")["kind"] == "bye"


def test_social_message_does_not_block_real_questions(matcher):
    """A real question containing a social word must still be answered."""
    result = matcher.match("how do I thank my mentor after the internship")
    assert result["kind"] == "answer"


# ----------------------------------------------------------------------
# Threshold constant
# ----------------------------------------------------------------------
def test_threshold_is_a_single_constant():
    """THRESHOLD must stay in one place, inside a sensible range."""
    assert isinstance(THRESHOLD, float)
    assert 0.1 <= THRESHOLD <= 0.6


def test_scores_are_reported(matcher):
    result = matcher.match("How long is the internship?")
    assert 0.0 <= result["score"] <= 1.0


# ----------------------------------------------------------------------
# faqs.json loading and validation
# ----------------------------------------------------------------------
def test_load_faqs_reads_real_file():
    from conftest import FAQ_FILE

    faqs = load_faqs(FAQ_FILE)
    assert len(faqs) == 15


def test_missing_file_raises_clear_error(tmp_path):
    with pytest.raises(FaqDataError, match="not found"):
        load_faqs(tmp_path / "does_not_exist.json")


def test_broken_json_raises_clear_error(tmp_faq_file):
    path = tmp_faq_file("[{ this is not json")
    with pytest.raises(FaqDataError, match="not valid JSON"):
        load_faqs(path)


def test_empty_list_raises_clear_error(tmp_faq_file):
    path = tmp_faq_file("[]")
    with pytest.raises(FaqDataError, match="non-empty"):
        load_faqs(path)


def test_missing_field_raises_clear_error(tmp_faq_file):
    path = tmp_faq_file(json.dumps([{"id": 1, "question": "Q?"}]))
    with pytest.raises(FaqDataError, match="missing the 'variations'"):
        load_faqs(path)


def test_matcher_from_broken_file_fails_cleanly(tmp_faq_file):
    path = tmp_faq_file("not json at all")
    with pytest.raises(FaqDataError):
        FaqMatcher.from_file(path)


# ----------------------------------------------------------------------
# Corpus sanity
# ----------------------------------------------------------------------
def test_faq_entries_have_required_fields(faqs):
    for entry in faqs:
        assert entry["question"].endswith("?")
        assert entry["variations"], f"{entry['question']} has no variations"
        assert len(entry["answer"]) > 20


def test_faq_ids_are_unique(faqs):
    ids = [entry["id"] for entry in faqs]
    assert len(ids) == len(set(ids))


def test_every_faq_question_matches_itself(matcher):
    """Each stored question must score above the threshold against itself."""
    for entry in matcher.faqs:
        result = matcher.match(entry["question"])
        assert result["kind"] == "answer", (
            f"{entry['question']!r} scored only {result['score']}"
        )
