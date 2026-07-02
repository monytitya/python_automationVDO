"""File parsing worker — runs in a QThread."""
from __future__ import annotations

from PySide6.QtCore import QThread, Signal

from app.services.file_service import FileService
from config.constants import ContentType


class FileParseWorker(QThread):
    """Background file parsing worker."""

    finished = Signal(str, str)   # (content, detected_content_type)
    error = Signal(str)
    progress = Signal(int)

    def __init__(self, file_service: FileService, source: str, source_type: str, ai_service=None, parent=None):
        """
        source: file path, URL, or YouTube link.
        source_type: 'file' | 'url' | 'youtube'
        """
        super().__init__(parent)
        self._svc = file_service
        self._source = source
        self._source_type = source_type
        self._ai = ai_service

    def run(self):
        try:
            self.progress.emit(10)
            if self._source_type == "file":
                from pathlib import Path
                from config.constants import SUPPORTED_EXTENSIONS, ContentType
                ext = Path(self._source).suffix.lstrip(".").lower()
                ctype = SUPPORTED_EXTENSIONS.get(ext, ContentType.TXT)

                if ctype == ContentType.VIDEO:
                    if not self._ai:
                        raise ValueError("AI Service is required for video transcription.")
                    self.progress.emit(30)
                    content = self._ai.transcribe_audio(self._source)
                    self.progress.emit(100)
                    self.finished.emit(content, ContentType.VIDEO.value)
                else:
                    content, ctype = self._svc.parse_file(self._source)
                    self.progress.emit(100)
                    self.finished.emit(content, ctype.value)
            elif self._source_type == "youtube":
                self.progress.emit(30)
                content = self._svc.fetch_youtube_transcript(self._source)
                self.progress.emit(100)
                self.finished.emit(content, ContentType.YOUTUBE.value)
            elif self._source_type == "url":
                self.progress.emit(30)
                content = self._svc.fetch_url(self._source)
                self.progress.emit(100)
                self.finished.emit(content, ContentType.URL.value)
            else:
                self.error.emit(f"Unknown source type: {self._source_type}")
        except Exception as e:
            self.error.emit(str(e))

