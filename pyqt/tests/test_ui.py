"""
Tests for ui.py — the chat window behaviour.

These tests create the real window on the offscreen Qt platform, so
they verify wiring (buttons, Enter key, clear, suggestions) without
opening a window on your desktop.
"""

from __future__ import annotations

import os

import pytest

# Must be set before Qt is imported, otherwise a window flashes on
# screen during the test run.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication  # noqa: E402

from ui import SUGGESTED_QUESTIONS, ChatWindow  # noqa: E402


@pytest.fixture(scope="session")
def app() -> QApplication:
    """One QApplication for the whole session (Qt allows only one)."""
    return QApplication.instance() or QApplication([])


@pytest.fixture()
def window(app, matcher) -> ChatWindow:
    win = ChatWindow(matcher)
    # Shown (offscreen) so child visibility checks behave as they do
    # for a real user: isVisible() is False under a hidden parent.
    win.show()
    app.processEvents()
    yield win
    win.deleteLater()
    app.processEvents()


def bot_messages(window: ChatWindow) -> list[str]:
    return [m["text"] for m in window.messages if m["role"] == "bot"]


def user_messages(window: ChatWindow) -> list[str]:
    return [m["text"] for m in window.messages if m["role"] == "user"]


# ----------------------------------------------------------------------
# Startup
# ----------------------------------------------------------------------
def test_window_has_default_size(window):
    assert window.width() == 900
    assert window.height() == 680
    assert window.minimumWidth() == 620
    assert window.minimumHeight() == 480


def test_welcome_message_is_first(window):
    assert window.messages[0]["role"] == "bot"
    assert "How may I help you" in bot_messages(window)[0]


def test_four_quick_questions(window):
    assert len(SUGGESTED_QUESTIONS) == 4
    buttons = [
        window.suggestion_list.itemAt(i).widget()
        for i in range(window.suggestion_list.count())
    ]
    assert len(buttons) == 4


# ----------------------------------------------------------------------
# Sending messages
# ----------------------------------------------------------------------
def test_known_question_gets_answer(window):
    window.input.setText("What is the refund policy?")
    window.send_message()

    assert user_messages(window)[-1] == "What is the refund policy?"
    assert "Refunds are issued" in bot_messages(window)[-1]
    # Input is cleared and focus returns to the box.
    assert window.input.text() == ""


def test_enter_key_sends(window):
    window.input.setText("How do I contact support?")
    window.input.returnPressed.emit()
    assert user_messages(window)[-1] == "How do I contact support?"


def test_empty_input_gets_polite_reply(window):
    window.input.setText("")
    window.send_message()
    assert bot_messages(window)[-1].startswith("Please type a question")


def test_unknown_question_shows_closest(window):
    window.input.setText("what is the weather today")
    window.send_message()

    assert "I do not know" in bot_messages(window)[-1]
    assert window.panel_head.text() == "CLOSEST QUESTIONS"
    assert window.suggestion_list.count() == 3


def test_clicking_a_suggestion_sends_it(window):
    window.input.setText("what is the weather today")
    window.send_message()

    button = window.suggestion_list.itemAt(0).widget()
    text = button.text()
    button.click()

    assert user_messages(window)[-1] == text


def test_quick_combo_sends_selected_question(window):
    window.quick.setCurrentIndex(1)  # first real question
    assert user_messages(window)[-1] == SUGGESTED_QUESTIONS[0]
    # Combo resets to its placeholder so it can be used again.
    assert window.quick.currentIndex() == 0


# ----------------------------------------------------------------------
# Panel, counter, clear
# ----------------------------------------------------------------------
def test_tabs_switch_category(window):
    window.tab_buttons["Fees"].click()
    assert window.tab_buttons["Fees"].property("active") is True
    assert window.tab_buttons["Suggested"].property("active") is False
    assert window.suggestion_list.count() > 0


def test_toggle_hides_suggestions_card(window):
    window.sug_toggle.click()
    assert not window.suggestions_card.isVisible()
    window.sug_toggle.click()
    assert window.suggestions_card.isVisible()


def test_counter_tracks_length(window):
    window.input.setText("hello")
    assert window.counter.text() == "5 / 2000"
    window.input.setText("x" * 2100)
    assert window.counter.property("over") is True


def test_clear_chat_resets(window):
    window.input.setText("What is CodeAlpha?")
    window.send_message()
    assert len(window.messages) > 1

    window.clear_chat()
    assert len(window.messages) == 1
    assert window.messages[0]["role"] == "bot"


def test_stylesheet_applies_cleanly(window, app):
    """The stylesheet must apply to the live window without errors."""
    from ui import STYLESHEET

    app.setStyleSheet(STYLESHEET)
    app.processEvents()
    # Repaint and re-read a styled widget to force the style engine to
    # parse every rule in STYLESHEET.
    window.sug_toggle.repaint()
    assert window.sug_toggle.objectName() == "sugToggle"
