"""Domain model: ChatMessage."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class ChatMessage:
    role: str           # "user" | "assistant" | "system"
    content: str
    id: Optional[int] = None
    session_id: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)

    def to_openai_dict(self) -> dict:
        return {"role": self.role, "content": self.content}
