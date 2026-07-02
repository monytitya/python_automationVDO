"""Chat Page — AI chat interface with story context."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTextEdit, QScrollArea, QFrame,
    QSizePolicy, QLineEdit,
)

from app.ui.components.widgets import ChatBubble, TypingIndicator


class ChatPage(QWidget):
    """AI Chat page."""

    message_sent = Signal(list, str)   # (messages_history, story_context)
    quiz_requested = Signal(str)        # story_context

    def __init__(self, parent=None):
        super().__init__(parent)
        self._messages: list[dict] = []
        self._story_context: str = ""
        self._current_ai_bubble: ChatBubble | None = None
        self._current_ai_text: str = ""
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(16)

        # ── Header ────────────────────────────────────────────────────────────
        header = QHBoxLayout()
        col = QVBoxLayout()
        col.setSpacing(2)
        title = QLabel("💬 AI Chat")
        title.setStyleSheet("font-size: 24px; font-weight: 700; color: #E8E8F0; background: transparent;")
        sub = QLabel("Ask anything about your story — characters, plot, ending, themes...")
        sub.setStyleSheet("font-size: 13px; color: #9090A0; background: transparent;")
        col.addWidget(title)
        col.addWidget(sub)
        header.addLayout(col)
        header.addStretch()

        self._quiz_btn = QPushButton("🎯 Generate Quiz")
        self._quiz_btn.setObjectName("secondaryBtn")
        self._quiz_btn.setFixedSize(140, 36)
        self._quiz_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._quiz_btn.clicked.connect(lambda: self.quiz_requested.emit(self._story_context))
        header.addWidget(self._quiz_btn)

        clear_btn = QPushButton("🗑 Clear")
        clear_btn.setObjectName("secondaryBtn")
        clear_btn.setFixedSize(80, 36)
        clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_btn.clicked.connect(self._clear_chat)
        header.addWidget(clear_btn)
        layout.addLayout(header)

        # ── Context Banner ────────────────────────────────────────────────────
        self._context_banner = QFrame()
        self._context_banner.setStyleSheet("""
            QFrame {
                background: rgba(108,99,255,0.1);
                border: 1px solid rgba(108,99,255,0.3);
                border-radius: 10px;
                padding: 4px;
            }
        """)
        cb_layout = QHBoxLayout(self._context_banner)
        cb_layout.setContentsMargins(12, 8, 12, 8)
        self._context_lbl = QLabel("📖  No story loaded. Summarize something first to chat about it.")
        self._context_lbl.setStyleSheet("color: #9090A0; font-size: 12px; background: transparent;")
        cb_layout.addWidget(self._context_lbl)
        layout.addWidget(self._context_banner)

        # ── Chat Scroll Area ──────────────────────────────────────────────────
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._scroll.setStyleSheet("QScrollArea { background: transparent; border: none; }")

        self._chat_container = QWidget()
        self._chat_container.setStyleSheet("background: transparent;")
        self._chat_layout = QVBoxLayout(self._chat_container)
        self._chat_layout.setSpacing(8)
        self._chat_layout.setContentsMargins(0, 8, 0, 8)
        self._chat_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Welcome message
        welcome_bubble = ChatBubble(
            "👋 Hello! I'm your AI story assistant.\n\n"
            "Load a story using the Summarizer, then come back here to chat about it. "
            "You can ask me about characters, plot, themes, ending — anything!\n\n"
            "**Quick examples:**\n"
            "- Who is the main villain?\n"
            "- Explain the ending.\n"
            "- What is the main theme?\n"
            "- Generate a quiz about this story.",
            role="assistant",
        )
        self._chat_layout.addWidget(welcome_bubble)

        # Typing indicator
        self._typing = TypingIndicator()
        self._typing.hide()
        self._chat_layout.addWidget(self._typing)

        self._chat_layout.addStretch()
        self._scroll.setWidget(self._chat_container)
        layout.addWidget(self._scroll, 1)

        # ── Quick Suggestions ─────────────────────────────────────────────────
        suggestions_layout = QHBoxLayout()
        suggestions_layout.setSpacing(8)
        for text in ["Who is the villain?", "Explain the ending", "Main themes?", "Strongest character?"]:
            btn = QPushButton(text)
            btn.setObjectName("secondaryBtn")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setFixedHeight(32)
            btn.clicked.connect(lambda _, t=text: self._send_message(t))
            suggestions_layout.addWidget(btn)
        suggestions_layout.addStretch()
        layout.addLayout(suggestions_layout)

        # ── Input Row ─────────────────────────────────────────────────────────
        input_row = QHBoxLayout()
        input_row.setSpacing(10)

        self._input = QLineEdit()
        self._input.setPlaceholderText("Ask anything about the story...")
        self._input.setMinimumHeight(46)
        self._input.returnPressed.connect(lambda: self._send_message(self._input.text()))

        send_btn = QPushButton("➤")
        send_btn.setObjectName("primaryBtn")
        send_btn.setFixedSize(46, 46)
        send_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        send_btn.clicked.connect(lambda: self._send_message(self._input.text()))
        send_btn.setFont(QFont("Segoe UI Symbol", 16))

        input_row.addWidget(self._input, 1)
        input_row.addWidget(send_btn)
        layout.addLayout(input_row)

    def _send_message(self, text: str) -> None:
        text = text.strip()
        if not text:
            return
        self._input.clear()

        # Add user bubble
        self._add_bubble(text, "user")
        self._messages.append({"role": "user", "content": text})

        # Show typing
        self._typing.start()
        self._scroll_to_bottom()

        # Prepare AI bubble placeholder
        self._current_ai_text = ""
        self._current_ai_bubble = ChatBubble("", role="assistant")
        self._chat_layout.insertWidget(self._chat_layout.count() - 2, self._current_ai_bubble)

        self.message_sent.emit(list(self._messages), self._story_context)

    def _add_bubble(self, text: str, role: str) -> None:
        bubble = ChatBubble(text, role=role)
        # Insert before stretch
        self._chat_layout.insertWidget(self._chat_layout.count() - 2, bubble)
        self._scroll_to_bottom()

    def _scroll_to_bottom(self) -> None:
        from PySide6.QtCore import QTimer
        QTimer.singleShot(50, lambda: self._scroll.verticalScrollBar().setValue(
            self._scroll.verticalScrollBar().maximum()
        ))

    def _clear_chat(self) -> None:
        self._messages.clear()
        while self._chat_layout.count() > 2:  # Keep typing indicator + stretch
            item = self._chat_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    # ── Public API ────────────────────────────────────────────────────────────

    def set_story_context(self, context: str, title: str = "") -> None:
        self._story_context = context
        if title:
            self._context_lbl.setText(f"📖  Chatting about: **{title}**")
        else:
            self._context_lbl.setText(f"📖  Story loaded ({len(context):,} chars). Ask me anything!")
        self._context_lbl.setStyleSheet("color: #6C63FF; font-size: 12px; font-weight: 500; background: transparent;")

    def append_token(self, token: str) -> None:
        self._current_ai_text += token
        if self._current_ai_bubble:
            self._current_ai_bubble.update_text(self._current_ai_text)
        self._scroll_to_bottom()

    def finish_response(self, full_text: str) -> None:
        self._typing.stop()
        if self._current_ai_bubble:
            self._current_ai_bubble.update_text(full_text)
        self._messages.append({"role": "assistant", "content": full_text})
        self._current_ai_bubble = None
        self._current_ai_text = ""
        self._scroll_to_bottom()

    def show_error(self, error: str) -> None:
        self._typing.stop()
        self._add_bubble(f"❌ Error: {error}", "assistant")
        if self._current_ai_bubble:
            self._current_ai_bubble.deleteLater()
            self._current_ai_bubble = None
