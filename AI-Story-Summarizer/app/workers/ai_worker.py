"""
AI Worker: runs streaming AI calls in a QThread so the UI never freezes.
Emits token-by-token signals for live streaming display.
"""
from __future__ import annotations

from typing import Optional

from PySide6.QtCore import QThread, Signal

from app.services.ai_service import AIService
from config.constants import ContentType, Language, SummaryType


class AISummaryWorker(QThread):
    """Background worker for streaming summary generation."""

    # Signals
    token_received = Signal(str)        # Each streamed token
    finished = Signal(str)              # Full completed text
    error = Signal(str)                 # Error message
    progress = Signal(int)              # Optional progress 0-100

    def __init__(
        self,
        ai_service: AIService,
        content: str,
        content_type: ContentType,
        summary_type: SummaryType,
        language: Language,
        extra_context: Optional[str] = None,
        parent=None,
    ):
        super().__init__(parent)
        self._ai = ai_service
        self._content = content
        self._content_type = content_type
        self._summary_type = summary_type
        self._language = language
        self._extra_context = extra_context
        self._full_text = ""
        self._cancelled = False

    def run(self):
        try:
            for token in self._ai.stream_summary(
                self._content,
                self._content_type,
                self._summary_type,
                self._language,
                self._extra_context,
            ):
                if self._cancelled:
                    break
                self._full_text += token
                self.token_received.emit(token)
            if not self._cancelled:
                self.finished.emit(self._full_text)
        except Exception as e:
            self.error.emit(str(e))

    def cancel(self):
        self._cancelled = True


class AIChatWorker(QThread):
    """Background worker for streaming chat responses."""

    token_received = Signal(str)
    finished = Signal(str)
    error = Signal(str)

    def __init__(
        self,
        ai_service: AIService,
        messages: list,
        story_context: Optional[str] = None,
        parent=None,
    ):
        super().__init__(parent)
        self._ai = ai_service
        self._messages = messages
        self._story_context = story_context
        self._full_text = ""
        self._cancelled = False

    def run(self):
        try:
            for token in self._ai.stream_chat(self._messages, self._story_context):
                if self._cancelled:
                    break
                self._full_text += token
                self.token_received.emit(token)
            if not self._cancelled:
                self.finished.emit(self._full_text)
        except Exception as e:
            self.error.emit(str(e))

    def cancel(self):
        self._cancelled = True


class AIQuizWorker(QThread):
    """Background worker for quiz generation."""

    token_received = Signal(str)
    finished = Signal(str)
    error = Signal(str)

    def __init__(self, ai_service: AIService, story_context: str, language: Language, parent=None):
        super().__init__(parent)
        self._ai = ai_service
        self._story_context = story_context
        self._language = language
        self._full_text = ""

    def run(self):
        try:
            for token in self._ai.generate_quiz(self._story_context, self._language):
                self._full_text += token
                self.token_received.emit(token)
            self.finished.emit(self._full_text)
        except Exception as e:
            self.error.emit(str(e))
