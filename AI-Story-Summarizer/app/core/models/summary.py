"""Domain model: Summary."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from config.constants import ContentType, SummaryType, Language


@dataclass
class Summary:
    id: Optional[int] = None
    title: str = ""
    content_type: ContentType = ContentType.MOVIE
    summary_type: SummaryType = SummaryType.SHORT
    language: Language = Language.ENGLISH
    input_text: str = ""
    output_text: str = ""
    model_used: str = "gpt-4.1"
    tokens_used: int = 0
    is_favorite: bool = False
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
