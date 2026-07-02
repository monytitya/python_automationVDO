"""Domain model: UserSettings."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class UserSettings:
    id: Optional[int] = None
    openai_api_key_encrypted: Optional[str] = None
    openai_model: str = "gpt-4.1"
    openai_temperature: float = 0.7
    openai_max_tokens: int = 4096
    openai_streaming: bool = True
    theme: str = "dark"
    language: str = "en"
    tts_rate: int = 175
    tts_volume: float = 1.0
    tts_voice_index: int = 0
    sidebar_collapsed: bool = False
    custom_prompt_template: Optional[str] = None
