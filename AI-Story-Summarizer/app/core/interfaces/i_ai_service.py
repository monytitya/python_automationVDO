"""Abstract AI service interface."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import AsyncIterator, Optional

from config.constants import ContentType, SummaryType, Language


class IAIService(ABC):
    """Defines the contract for the AI summarization service."""

    @abstractmethod
    def generate_summary(
        self,
        content: str,
        content_type: ContentType,
        summary_type: SummaryType,
        language: Language,
        extra_context: Optional[str] = None,
    ) -> str:
        """Generate a full summary (non-streaming)."""
        ...

    @abstractmethod
    def stream_summary(
        self,
        content: str,
        content_type: ContentType,
        summary_type: SummaryType,
        language: Language,
        extra_context: Optional[str] = None,
    ) -> AsyncIterator[str]:
        """Stream a summary token-by-token."""
        ...

    @abstractmethod
    def chat(
        self,
        messages: list[dict],
        story_context: Optional[str] = None,
    ) -> AsyncIterator[str]:
        """Stream a chat response given conversation history."""
        ...
