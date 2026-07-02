"""
Text-to-Speech service using pyttsx3 (offline, cross-platform).
"""
from __future__ import annotations

import threading
from typing import Callable, List, Optional


class TTSService:
    """Offline TTS service with voice/speed selection."""

    def __init__(self):
        self._engine = None
        self._voices: List = []
        self._is_speaking = False
        self._lock = threading.Lock()
        self._init_engine()

    def _init_engine(self) -> None:
        try:
            import pyttsx3
            self._engine = pyttsx3.init()
            self._voices = self._engine.getProperty("voices") or []
        except Exception:
            self._engine = None

    def is_available(self) -> bool:
        return self._engine is not None

    def get_voices(self) -> List[str]:
        """Return list of available voice names."""
        if not self._voices:
            return ["Default"]
        return [v.name for v in self._voices]

    def set_voice(self, index: int) -> None:
        if self._engine and self._voices and 0 <= index < len(self._voices):
            self._engine.setProperty("voice", self._voices[index].id)

    def set_rate(self, rate: int) -> None:
        """Set speech rate (words per minute). Default ~175."""
        if self._engine:
            self._engine.setProperty("rate", rate)

    def set_volume(self, volume: float) -> None:
        """Set volume (0.0 – 1.0)."""
        if self._engine:
            self._engine.setProperty("volume", max(0.0, min(1.0, volume)))

    def speak(self, text: str, on_done: Optional[Callable] = None) -> None:
        """Speak text in a background thread."""
        if not self._engine:
            if on_done:
                on_done()
            return

        def _run():
            with self._lock:
                self._is_speaking = True
                try:
                    self._engine.say(text)
                    self._engine.runAndWait()
                except Exception:
                    pass
                finally:
                    self._is_speaking = False
                    if on_done:
                        on_done()

        t = threading.Thread(target=_run, daemon=True)
        t.start()

    def stop(self) -> None:
        if self._engine and self._is_speaking:
            try:
                self._engine.stop()
            except Exception:
                pass
            self._is_speaking = False

    @property
    def is_speaking(self) -> bool:
        return self._is_speaking
