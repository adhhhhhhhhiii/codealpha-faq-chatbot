"""
Tests for nlp.py — the preprocessing pipeline.
"""

from __future__ import annotations

from nlp import KEEP_WORDS, preprocess, normalize


def test_lowercases_input():
    assert preprocess("What Is The Fee") == preprocess("what is the fee")


def test_removes_punctuation():
    tokens = preprocess("How much does it cost?!?")
    assert all(token.isalpha() for token in tokens)
    assert "?" not in tokens and "!" not in tokens


def test_removes_common_stopwords():
    tokens = preprocess("the course is very expensive")
    assert "the" not in tokens
    assert "is" not in tokens
    assert "very" not in tokens


def test_keeps_question_words():
    """what/when/where/how/who/which must survive stopword removal."""
    tokens = preprocess("what when where how who which")
    for word in KEEP_WORDS:
        assert word in tokens


def test_lemmatizes_words():
    # Plural "fees" should collapse to the singular lemma.
    assert "fee" in preprocess("what are the fees for the internship")


def test_normalize_joins_tokens():
    result = normalize("What is the fee?")
    assert isinstance(result, str)
    assert " " in result
    assert "?" not in result


def test_empty_string_returns_empty_list():
    assert preprocess("") == []


def test_punctuation_only_returns_empty_list():
    assert preprocess("!!! ??? ...") == []


def test_numbers_are_removed():
    assert "4" not in preprocess("the program lasts 4 weeks")
