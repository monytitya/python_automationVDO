"""
Application configuration using pydantic-settings.
Reads from environment variables and .env file.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


# ── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

ASSETS_DIR = BASE_DIR / "assets"
ICONS_DIR = ASSETS_DIR / "icons"


class Settings(BaseSettings):
    """Central application settings with env-var / .env support."""

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── App ──────────────────────────────────────────────────────────────────
    app_name: str = "AI Story & Movie Summarizer"
    app_version: str = "1.0.0"
    debug: bool = False

    # ── Database ─────────────────────────────────────────────────────────────
    database_url: str = f"sqlite:///{DATA_DIR / 'app.db'}"

    # ── OpenAI ───────────────────────────────────────────────────────────────
    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")
    openai_model: str = "gpt-4.1"
    openai_temperature: float = 0.7
    openai_max_tokens: int = 4096
    openai_streaming: bool = True

    # ── TTS ──────────────────────────────────────────────────────────────────
    tts_rate: int = 175         # words per minute
    tts_volume: float = 1.0
    tts_voice_index: int = 0

    # ── UI ───────────────────────────────────────────────────────────────────
    theme: str = "dark"         # "dark" | "light"
    language: str = "en"        # default summary language
    sidebar_collapsed: bool = False

    # ── Security ─────────────────────────────────────────────────────────────
    encryption_key_file: Path = DATA_DIR / ".enc_key"


# Singleton
settings = Settings()
