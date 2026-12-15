"""
ui.py — the PyQt6 window for the FAQ chatbot.

Layout follows the approved mockup (light theme, card stack):

    +----------------------------------------------------------+
    | hero card: title + subtitle + robot mascot               |
    +----------------------------------------------------------+
    | transcript: plain rows, Assistant / You, timestamps,     |
    |             suggestion buttons when the bot does not know|
    +----------------------------------------------------------+
    | composer card: input, Suggestions toggle, quick answers, |
    |                round dark Send button                    |
    +----------------------------------------------------------+
    | suggestions card: category tabs + clickable questions    |
    +----------------------------------------------------------+
    | footer: Clear Chat, character counter                    |
    +----------------------------------------------------------+

This file owns all presentation. It calls matcher.FaqMatcher for every
answer and never contains matching logic itself.
"""

from __future__ import annotations

from datetime import datetime

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPaintEvent, QPainter
from PyQt6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from matcher import FaqMatcher, MAX_QUERY_CHARS

# ----------------------------------------------------------------------
# One stylesheet for the whole project (section 4: one stylesheet per
# project). Colours follow the LexiBridge theme shared with the HTML
# mockup and the translator studio; the accent is #2563EB.
# ----------------------------------------------------------------------
STYLESHEET = """
/* ----------------------------------------------------------------------
   LexiBridge theme - matches the translator studio and the HTML mockup.
   One accent colour (#2563eb), cool neutral surfaces, 14px card radius.
   ---------------------------------------------------------------------- */

/* ---------- Window and cards ---------- */
QMainWindow, QWidget#root {
    background: #F6F8FB;
}
QFrame#card {
    background: #FFFFFF;
    border: 1px solid #E3E8EF;
    border-radius: 14px;
}

/* ---------- Typography ---------- */
QLabel#title {
    font-family: "Inter", "Segoe UI Variable Text", "Segoe UI", Arial, sans-serif;
    font-size: 15pt;
    font-weight: 700;
    color: #0F172A;
}
QLabel#subtitle {
    font-family: "Inter", "Segoe UI Variable Text", "Segoe UI", Arial, sans-serif;
    color: #64748B;
    font-size: 10pt;
}
QLabel#who {
    font-family: "Inter", "Segoe UI Variable Text", "Segoe UI", Arial, sans-serif;
    color: #94A3B8;
    font-size: 8.5pt;
    font-weight: 700;
}
QLabel#whoBot {
    font-family: "Inter", "Segoe UI Variable Text", "Segoe UI", Arial, sans-serif;
    color: #2563EB;
    font-size: 8.5pt;
    font-weight: 700;
}
QLabel#stamp {
    font-family: "Inter", "Segoe UI Variable Text", "Segoe UI", Arial, sans-serif;
    color: #94A3B8;
    font-size: 8.5pt;
}
QLabel#counter {
    font-family: "Inter", "Segoe UI Variable Text", "Segoe UI", Arial, sans-serif;
    color: #94A3B8;
    font-size: 9.5pt;
}
QLabel#counter[over="true"] { color: #DC2626; font-weight: 600; }
QLabel#panelHead {
    font-family: "Inter", "Segoe UI Variable Text", "Segoe UI", Arial, sans-serif;
    color: #94A3B8;
    font-size: 8.5pt;
    font-weight: 700;
}

/* ---------- Chat rows ---------- */
QLabel#bubbleBot {
    background: #F8FAFC;
    border: 1px solid #E3E8EF;
    border-radius: 14px;
    padding: 10px 14px;
    color: #0F172A;
    font-size: 10.5pt;
}
QLabel#bubbleUser {
    background: #2563EB;
    border: 1px solid #2563EB;
    border-radius: 14px;
    padding: 10px 14px;
    color: #FFFFFF;
    font-size: 10.5pt;
}
QScrollArea#transcript {
    background: #FFFFFF;
    border: 1px solid #E3E8EF;
    border-radius: 14px;
}
QScrollArea#transcript > QWidget > QWidget { background: transparent; }

/* ---------- Composer ---------- */
QLineEdit#ask {
    background: transparent;
    border: none;
    font-family: "Inter", "Segoe UI Variable Text", "Segoe UI", Arial, sans-serif;
    font-size: 12.5pt;
    padding: 6px 2px;
    color: #0F172A;
}
QLineEdit#ask:focus { background: #F8FAFC; border-radius: 8px; }
QLineEdit#ask::placeholder { color: #94A3B8; }

/* ---------- Buttons ---------- */
QPushButton {
    font-family: "Inter", "Segoe UI Variable Text", "Segoe UI", Arial, sans-serif;
    font-size: 10pt;
    padding: 8px 14px;
    border-radius: 999px;
    border: 1px solid #E3E8EF;
    background: #F8FAFC;
    color: #334155;
}
QPushButton:hover  { background: #F1F5F9; color: #0F172A; border-color: #CBD5E1; }
QPushButton:pressed { background: #E7EDF4; }
QPushButton:focus {
    border: 1px solid #2563EB;
    background: #EFF6FF;
    color: #0F172A;
}
QPushButton:disabled {
    background: #F1F5F9;
    color: #CBD5E1;
    border: 1px solid #E3E8EF;
}

/* Accent Send button */
QPushButton#send {
    background: #2563EB;
    border: 1px solid #2563EB;
    color: #FFFFFF;
    padding: 8px 18px;
    font-weight: 600;
}
QPushButton#send:hover  { background: #1D4ED8; border-color: #1D4ED8; }
QPushButton#send:pressed { background: #1E40AF; }
QPushButton#send:focus  { background: #2563EB; border: 2px solid #93C5FD; }
QPushButton#send:disabled { background: #94A3B8; border: 1px solid #94A3B8; }
QLabel#sendLabel {
    color: #FFFFFF;
    background: transparent;
    border: none;
    font-size: 10pt;
    font-weight: 600;
}

/* Tinted Suggestions toggle */
QPushButton#sugToggle {
    background: #EFF6FF;
    border: 1px solid transparent;
    color: #2563EB;
    font-weight: 600;
}
QPushButton#sugToggle:hover  { background: #EFF6FF; border-color: #2563EB; }
QPushButton#sugToggle:pressed { background: #DBEAFE; }
QPushButton#sugToggle[checked="false"] {
    background: #F8FAFC;
    border: 1px solid #E3E8EF;
    color: #334155;
    font-weight: 500;
}

/* Category tabs */
QPushButton#tab {
    background: #F8FAFC;
    border: 1px solid #E3E8EF;
    color: #64748B;
    padding: 7px 13px;
}
QPushButton#tab:hover  { background: #F1F5F9; color: #0F172A; }
QPushButton#tab[active="true"] {
    background: #EFF6FF;
    border: 1px solid transparent;
    color: #2563EB;
    font-weight: 600;
}

/* Suggestion items */
QPushButton#sugItem {
    background: transparent;
    border: 1px solid transparent;
    border-radius: 10px;
    color: #334155;
    padding: 9px 12px;
    text-align: left;
}
QPushButton#sugItem:hover  { background: #EFF6FF; color: #2563EB; }
QPushButton#sugItem:pressed { background: #DBEAFE; }
QPushButton#sugItem:focus  { border: 1px solid #2563EB; background: #EFF6FF; }

/* Quick answers combo, drawn as a pill */
QComboBox#quick {
    font-family: "Inter", "Segoe UI Variable Text", "Segoe UI", Arial, sans-serif;
    font-size: 10pt;
    padding: 8px 14px;
    border-radius: 999px;
    border: 1px solid #E3E8EF;
    background: #F8FAFC;
    color: #334155;
    min-width: 130px;
}
QComboBox#quick:hover  { background: #F1F5F9; color: #0F172A; border-color: #CBD5E1; }
QComboBox#quick:focus  { border: 1px solid #2563EB; background: #EFF6FF; }
QComboBox#quick::drop-down { border: none; width: 22px; }
QComboBox#quick QAbstractItemView {
    background: #FFFFFF;
    border: 1px solid #E3E8EF;
    border-radius: 10px;
    color: #0F172A;
    selection-background-color: #EFF6FF;
    selection-color: #0F172A;
    outline: none;
}

/* Footer */
QPushButton#clear {
    background: transparent;
    border: 1px solid #E3E8EF;
    color: #64748B;
}
QPushButton#clear:hover { background: #F1F5F9; color: #0F172A; border-color: #CBD5E1; }

/* Scrollbars */
QScrollArea { border: none; }
QScrollBar:vertical {
    background: transparent;
    width: 10px;
    margin: 4px;
}
QScrollBar::handle:vertical {
    background: #CBD5E1;
    border-radius: 5px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover { background: #94A3B8; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
"""

# Quick questions shown under the Suggested tab (section 5: four
# quick-question buttons).
SUGGESTED_QUESTIONS = [
    "Who is eligible to apply?",
    "Is there a fee, and how much?",
    "How do I verify a certificate?",
    "How do I contact support?",
]

# Category tabs and the keywords that decide which FAQs belong to them.
CATEGORIES: dict[str, list[str]] = {
    "Eligibility": ["eligib", "apply", "join", "student", "beginner",
                    "domain", "track", "program", "course"],
    "Fees": ["fee", "cost", "charge", "refund", "pay", "money", "price"],
    "Certificates": ["certificate", "verify", "verification", "lor",
                     "recommendation", "offer letter"],
    "Contact": ["contact", "support", "email", "phone", "office",
                "address", "hours"],
}
CATEGORY_TABS = ["Suggested", *CATEGORIES.keys()]


class Mascot(QWidget):
    """The robot mascot, drawn with QPainter so no image file is needed."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedSize(118, 118)

    def paintEvent(self, event: QPaintEvent) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        shell = QColor("#FFFFFF")
        shell_low = QColor("#D7D7DD")
        shell2 = QColor("#F2F2F5")
        shell2_low = QColor("#C7C7CE")
        visor = QColor("#0F172A")
        eye = QColor("#2563EB")

        # Arms
        painter.setBrush(shell2)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(6, 58, 16, 34, 8, 8)
        painter.drawRoundedRect(98, 58, 16, 34, 8, 8)

        # Antenna
        painter.setBrush(shell2_low)
        painter.drawRoundedRect(56, 8, 8, 16, 4, 4)
        painter.drawEllipse(53, 1, 14, 14)

        # Head
        painter.setBrush(shell)
        painter.setPen(QColor("#E4E4E9"))
        painter.drawRoundedRect(20, 22, 80, 64, 26, 26)

        # Visor and eyes
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(visor)
        painter.drawRoundedRect(31, 34, 58, 40, 16, 16)
        painter.setBrush(eye)
        painter.drawRoundedRect(42, 46, 12, 16, 6, 6)
        painter.drawRoundedRect(66, 46, 12, 16, 6, 6)

        # Lower body
        painter.setBrush(shell2)
        painter.setPen(QColor("#E4E4E9"))
        painter.drawRoundedRect(36, 84, 48, 24, 12, 12)
        painter.end()


class ChatWindow(QWidget):
    """Main window: transcript, composer, suggestions and footer."""

    def __init__(self, matcher: FaqMatcher) -> None:
        super().__init__()
        self.matcher = matcher
        # Every message row is remembered so tests and Clear Chat can
        # inspect or remove them.
        self.messages: list[dict] = []
        self._active_tab = "Suggested"

        self.setObjectName("root")
        self.setWindowTitle("CodeAlpha FAQ Assistant")
        self.resize(900, 680)
        self.setMinimumSize(620, 480)

        self._build_ui()
        self._set_tab_order()

        # Welcome message from the sheet, section 5.
        self._add_message(
            "bot",
            "Hello. How may I help you with the CodeAlpha internship? "
            "Ask about eligibility, fees, certificates, deadlines or "
            "support.",
        )
        self._refresh_suggestions("Suggested")

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(12)

        root.addWidget(self._build_hero())
        root.addWidget(self._build_transcript(), stretch=1)
        root.addWidget(self._build_composer())
        root.addWidget(self._build_suggestions_card())
        root.addWidget(self._build_footer())

    def _build_hero(self) -> QFrame:
        card = QFrame(self)
        card.setObjectName("card")
        layout = QHBoxLayout(card)
        layout.setContentsMargins(26, 20, 26, 20)
        layout.setSpacing(16)

        text = QVBoxLayout()
        text.setSpacing(4)
        title = QLabel()
        title.setObjectName("title")
        # Mixed typography like the reference: "questions" in italic serif.
        title.setText(
            'Turn your <span style="font-family: Georgia, serif; '
            'font-style: italic; color: #2563EB;">questions</span> into answers'
        )
        subtitle = QLabel("CodeAlpha internship FAQ assistant")
        subtitle.setObjectName("subtitle")
        text.addWidget(title)
        text.addWidget(subtitle)

        layout.addLayout(text)
        layout.addStretch(1)
        layout.addWidget(Mascot(card), alignment=Qt.AlignmentFlag.AlignBottom)
        return card

    def _build_transcript(self) -> QScrollArea:
        scroll = QScrollArea(self)
        scroll.setObjectName("transcript")
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        inner = QWidget()
        self.transcript_layout = QVBoxLayout(inner)
        self.transcript_layout.setContentsMargins(16, 16, 16, 16)
        self.transcript_layout.setSpacing(12)
        self.transcript_layout.addStretch(1)
        scroll.setWidget(inner)
        # Keep an explicit reference: walking parentWidget() from the
        # layout crosses QScrollArea's internal viewport, and a direct
        # reference cannot go stale while the window exists.
        self.transcript = scroll
        return scroll

    def _build_composer(self) -> QFrame:
        card = QFrame(self)
        card.setObjectName("card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 14, 16, 16)
        layout.setSpacing(12)

        self.input = QLineEdit()
        self.input.setObjectName("ask")
        self.input.setPlaceholderText("What do you want to ask?")
        self.input.returnPressed.connect(self.send_message)
        layout.addWidget(self.input)

        controls = QHBoxLayout()
        controls.setSpacing(10)

        self.sug_toggle = QPushButton("Suggestions")
        self.sug_toggle.setObjectName("sugToggle")
        self.sug_toggle.setCheckable(True)
        self.sug_toggle.setChecked(True)
        self.sug_toggle.clicked.connect(self._toggle_suggestions)
        controls.addWidget(self.sug_toggle)

        controls.addStretch(1)

        self.quick = QComboBox()
        self.quick.setObjectName("quick")
        self.quick.addItem("Quick answers")
        for question in SUGGESTED_QUESTIONS:
            self.quick.addItem(question)
        self.quick.currentIndexChanged.connect(self._quick_picked)
        controls.addWidget(self.quick)

        self.send_button = QPushButton()
        self.send_button.setObjectName("send")
        self.send_button.setFixedHeight(38)
        self.send_button.setMinimumWidth(92)
        self.send_button.setToolTip("Send the question (Enter)")
        self.send_button.clicked.connect(self.send_message)
        arrow = QLabel()
        arrow.setObjectName("sendLabel")
        arrow.setText("Send")
        arrow.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.send_button.setLayout(QHBoxLayout())
        self.send_button.layout().addWidget(arrow)
        self.send_button.layout().setContentsMargins(18, 0, 18, 0)
        controls.addWidget(self.send_button)

        layout.addLayout(controls)
        return card

    def _build_suggestions_card(self) -> QFrame:
        self.suggestions_card = QFrame(self)
        self.suggestions_card.setObjectName("card")
        layout = QVBoxLayout(self.suggestions_card)
        layout.setContentsMargins(16, 12, 16, 16)
        layout.setSpacing(10)

        self.panel_head = QLabel("SUGGESTED QUESTIONS")
        self.panel_head.setObjectName("panelHead")
        layout.addWidget(self.panel_head)

        tabs_row = QHBoxLayout()
        tabs_row.setSpacing(8)
        self.tab_buttons: dict[str, QPushButton] = {}
        for name in CATEGORY_TABS:
            button = QPushButton(name)
            button.setObjectName("tab")
            button.setProperty("active", name == "Suggested")
            button.clicked.connect(
                lambda _checked=False, tab=name: self._tab_clicked(tab)
            )
            self.tab_buttons[name] = button
            tabs_row.addWidget(button)
        tabs_row.addStretch(1)
        layout.addLayout(tabs_row)

        self.suggestion_list = QVBoxLayout()
        self.suggestion_list.setSpacing(6)
        layout.addLayout(self.suggestion_list)
        return self.suggestions_card

    def _build_footer(self) -> QWidget:
        footer = QWidget(self)
        row = QHBoxLayout(footer)
        row.setContentsMargins(4, 0, 4, 0)
        row.setSpacing(10)

        self.clear_button = QPushButton("Clear Chat")
        self.clear_button.setObjectName("clear")
        self.clear_button.clicked.connect(self.clear_chat)
        row.addWidget(self.clear_button)

        row.addStretch(1)

        self.counter = QLabel("0 / 2000")
        self.counter.setObjectName("counter")
        row.addWidget(self.counter)

        self.input.textChanged.connect(self._update_counter)
        return footer

    def _set_tab_order(self) -> None:
        """Logical keyboard order: type, then act, then browse."""
        order = [self.input, self.sug_toggle, self.quick, self.send_button]
        for name in CATEGORY_TABS:
            order.append(self.tab_buttons[name])
        order.append(self.clear_button)
        for index in range(len(order) - 1):
            self.setTabOrder(order[index], order[index + 1])

    # ------------------------------------------------------------------
    # Chat behaviour
    # ------------------------------------------------------------------
    def send_message(self) -> None:
        """Read the input, ask the matcher, show the reply."""
        text = self.input.text()
        self._add_message("user", text)
        result = self.matcher.match(text)
        self._add_message("bot", result["reply"])
        self.input.clear()
        self.input.setFocus()

        if result["kind"] == "unknown":
            self._show_closest(result["suggestions"])
        else:
            # A real answer: put the panel back on the current category.
            self._refresh_suggestions(self._active_tab)

    def clear_chat(self) -> None:
        """Remove every row and start again with the welcome message."""
        for message in self.messages:
            for widget in message["widgets"]:
                widget.deleteLater()
                self.transcript_layout.removeWidget(widget)
        self.messages.clear()
        self._add_message(
            "bot",
            "Hello. How may I help you with the CodeAlpha internship? "
            "Ask about eligibility, fees, certificates, deadlines or "
            "support.",
        )
        self._refresh_suggestions("Suggested")

    def _add_message(self, role: str, text: str) -> None:
        """Append one plain row (label, bubble, timestamp)."""
        row = QWidget()
        row_layout = QVBoxLayout(row)
        row_layout.setContentsMargins(0, 0, 0, 0)
        row_layout.setSpacing(3)

        who = QLabel("ASSISTANT" if role == "bot" else "YOU")
        who.setObjectName("whoBot" if role == "bot" else "who")

        bubble = QLabel(text.strip() or " ")
        bubble.setObjectName("bubbleBot" if role == "bot" else "bubbleUser")
        bubble.setWordWrap(True)
        bubble.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        bubble.setMaximumWidth(620)
        bubble.setSizePolicy(
            QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred
        )

        stamp = QLabel(datetime.now().strftime("%H:%M"))
        stamp.setObjectName("stamp")

        row_layout.addWidget(who)
        row_layout.addWidget(bubble)
        row_layout.addWidget(stamp)

        # Insert before the trailing stretch so rows stack from the top.
        index = self.transcript_layout.count() - 1
        if role == "user":
            # User rows sit on the right, like the reference mockup.
            self.transcript_layout.insertWidget(
                index, row, 0, Qt.AlignmentFlag.AlignRight
            )
        else:
            self.transcript_layout.insertWidget(index, row, 0,
                                                Qt.AlignmentFlag.AlignLeft)

        self.messages.append(
            {"role": role, "text": text, "widgets": [who, bubble, stamp]}
        )
        # Scroll immediately instead of via QTimer.singleShot: a pending
        # timer would fire after the window is destroyed and crash the
        # process with exit code 0xC0000409.
        self._scroll_to_bottom()

    def _scroll_to_bottom(self) -> None:
        """Jump the transcript to the newest message.

        The layout is activated first so the scrollbar range includes
        the row that was just inserted.
        """
        self.transcript_layout.activate()
        bar = self.transcript.verticalScrollBar()
        bar.setValue(bar.maximum())

    # ------------------------------------------------------------------
    # Suggestions panel
    # ------------------------------------------------------------------
    def _tab_clicked(self, name: str) -> None:
        for tab_name, button in self.tab_buttons.items():
            button.setProperty("active", tab_name == name)
            button.style().unpolish(button)
            button.style().polish(button)
        self._active_tab = name
        self._refresh_suggestions(name)

    def _refresh_suggestions(self, category: str) -> None:
        """Fill the panel with the questions of one category."""
        self._clear_suggestion_list()
        self.panel_head.setText(
            "SUGGESTED QUESTIONS" if category == "Suggested"
            else category.upper()
        )
        if category == "Suggested":
            questions = list(SUGGESTED_QUESTIONS)
        else:
            keywords = CATEGORIES[category]
            questions = [
                entry["question"]
                for entry in self.matcher.faqs
                if self._matches(entry, keywords)
            ][:6]
        for question in questions:
            self._add_suggestion_button(question)

    def _show_closest(self, questions: list[str]) -> None:
        """Show the three closest questions after an unknown reply."""
        self._clear_suggestion_list()
        self.panel_head.setText("CLOSEST QUESTIONS")
        for question in questions:
            self._add_suggestion_button(question)

    def _add_suggestion_button(self, question: str) -> None:
        button = QPushButton(question)
        button.setObjectName("sugItem")
        # Long questions stretch the pill instead of wrapping; the
        # layout keeps them on one line.
        button.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        button.clicked.connect(
            lambda _checked=False, q=question: self._ask_suggestion(q)
        )
        self.suggestion_list.addWidget(button)

    def _clear_suggestion_list(self) -> None:
        while self.suggestion_list.count():
            item = self.suggestion_list.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    @staticmethod
    def _matches(entry: dict, keywords: list[str]) -> bool:
        haystack = (
            entry["question"]
            + " "
            + " ".join(entry["variations"])
            + " "
            + entry["answer"]
        ).lower()
        return any(keyword in haystack for keyword in keywords)

    def _ask_suggestion(self, question: str) -> None:
        """Send a question that the user clicked instead of typed."""
        self.input.setText(question)
        self.send_message()

    def _toggle_suggestions(self, checked: bool) -> None:
        self.suggestions_card.setVisible(checked)

    def _quick_picked(self, index: int) -> None:
        if index <= 0:
            return  # "Quick answers" placeholder, not a question
        question = self.quick.itemText(index)
        self.quick.setCurrentIndex(0)
        self._ask_suggestion(question)

    def _update_counter(self, text: str) -> None:
        over = len(text) > MAX_QUERY_CHARS
        self.counter.setText(f"{len(text)} / {MAX_QUERY_CHARS}")
        self.counter.setProperty("over", over)
        self.counter.style().unpolish(self.counter)
        self.counter.style().polish(self.counter)

