"""
Shared test fixtures for the FAQ chatbot tests.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

# Make the project root importable, so tests can `import matcher`
# regardless of how pytest was started.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from matcher import FaqMatcher  # noqa: E402  (after the path setup)

# The real data file that ships with the project.
FAQ_FILE = Path(__file__).resolve().parent.parent / "faqs.json"


@pytest.fixture(scope="session")
def faqs() -> list[dict]:
    """The real FAQ list, loaded once for the whole test session."""
    return json.loads(FAQ_FILE.read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def matcher(faqs: list[dict]) -> FaqMatcher:
    """A matcher fitted on the real FAQ list."""
    return FaqMatcher(faqs)


@pytest.fixture()
def tmp_faq_file(tmp_path: Path) -> Path:
    """Helper that writes an arbitrary JSON body to a temporary file."""
    def write(content: str, name: str = "faqs.json") -> Path:
        target = tmp_path / name
        target.write_text(content, encoding="utf-8")
        return target

    return write
