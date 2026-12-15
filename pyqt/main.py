"""
main.py — entry point for the CodeAlpha FAQ chatbot.

Run it with:  python main.py

Responsibilities:
    1. create the Qt application
    2. load faqs.json through the matcher (fails with a clear message
       if the file is missing or broken)
    3. apply the one stylesheet and show the window
"""

from __future__ import annotations

import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication, QMessageBox

from matcher import FaqDataError, FaqMatcher
from nlp import NltkDataError
from ui import STYLESHEET, ChatWindow

# faqs.json lives next to this file, so the chatbot works no matter
# which directory it is started from.
BASE_DIR = Path(__file__).resolve().parent
FAQ_FILE = BASE_DIR / "faqs.json"


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("CodeAlpha FAQ Assistant")

    # Load the FAQ data first: if it is broken, tell the user plainly
    # instead of showing an empty chat with a traceback.
    try:
        matcher = FaqMatcher.from_file(FAQ_FILE)
    except (FaqDataError, NltkDataError) as exc:
        QMessageBox.critical(
            None,
            "Could not start the FAQ assistant",
            str(exc),
        )
        return 1

    app.setStyleSheet(STYLESHEET)

    window = ChatWindow(matcher)
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
