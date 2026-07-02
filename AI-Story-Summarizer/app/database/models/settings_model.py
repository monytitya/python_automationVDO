"""ORM model: Settings table (single-row user config)."""
from __future__ import annotations

from sqlalchemy import Boolean, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class SettingsORM(Base):
    __tablename__ = "settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    openai_api_key_encrypted: Mapped[str] = mapped_column(Text, nullable=True)
    openai_model: Mapped[str] = mapped_column(String(64), default="gpt-4.1")
    openai_temperature: Mapped[float] = mapped_column(Float, default=0.7)
    openai_max_tokens: Mapped[int] = mapped_column(Integer, default=4096)
    openai_streaming: Mapped[bool] = mapped_column(Boolean, default=True)
    theme: Mapped[str] = mapped_column(String(16), default="dark")
    language: Mapped[str] = mapped_column(String(8), default="en")
    tts_rate: Mapped[int] = mapped_column(Integer, default=175)
    tts_volume: Mapped[float] = mapped_column(Float, default=1.0)
    tts_voice_index: Mapped[int] = mapped_column(Integer, default=0)
    sidebar_collapsed: Mapped[bool] = mapped_column(Boolean, default=False)
    custom_prompt_template: Mapped[str] = mapped_column(Text, nullable=True)

    def __repr__(self) -> str:
        return f"<Settings model={self.openai_model!r} theme={self.theme!r}>"
