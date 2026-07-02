"""Settings Page — API key, AI model, TTS, and theme configuration."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QComboBox, QSlider,
    QGroupBox, QScrollArea, QFrame, QCheckBox,
    QSpinBox, QDoubleSpinBox,
)

from config.constants import AI_MODELS, LANGUAGE_LABELS, Language


class SettingsPage(QWidget):
    """Full settings page."""

    save_requested = Signal(dict)       # emits settings dict
    api_key_changed = Signal(str)       # plaintext API key

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 24, 32, 24)
        root.setSpacing(0)

        title = QLabel("⚙ Settings")
        title.setStyleSheet("font-size: 24px; font-weight: 700; color: #E8E8F0; background: transparent; margin-bottom: 4px;")
        sub = QLabel("Configure your AI, appearance, and voice preferences")
        sub.setStyleSheet("font-size: 13px; color: #9090A0; background: transparent; margin-bottom: 20px;")
        root.addWidget(title)
        root.addWidget(sub)

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea { background: transparent; border: none; }")
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        cv = QVBoxLayout(container)
        cv.setSpacing(20)
        cv.setContentsMargins(0, 0, 8, 0)

        # ── OpenAI Settings ───────────────────────────────────────────────────
        ai_group = self._make_group("🤖  AI Configuration")
        ag = QVBoxLayout(ai_group)
        ag.setSpacing(14)

        ag.addWidget(self._lbl("OpenAI API Key"))
        self._api_key_input = QLineEdit()
        self._api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self._api_key_input.setPlaceholderText("sk-proj-...")
        self._api_key_input.setMinimumHeight(40)
        show_btn = QPushButton("👁")
        show_btn.setObjectName("iconBtn")
        show_btn.setFixedSize(36, 36)
        show_btn.setCheckable(True)
        show_btn.toggled.connect(
            lambda checked: self._api_key_input.setEchoMode(
                QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password
            )
        )
        key_row = QHBoxLayout()
        key_row.addWidget(self._api_key_input, 1)
        key_row.addWidget(show_btn)
        ag.addLayout(key_row)

        ag.addWidget(self._lbl("AI Model"))
        self._model_combo = QComboBox()
        self._model_combo.addItems(AI_MODELS)
        ag.addWidget(self._model_combo)

        ag.addWidget(self._lbl("Temperature (Creativity)"))
        temp_row = QHBoxLayout()
        self._temp_slider = QSlider(Qt.Orientation.Horizontal)
        self._temp_slider.setRange(0, 20)
        self._temp_slider.setValue(7)
        self._temp_slider.setTickInterval(1)
        self._temp_lbl = QLabel("0.7")
        self._temp_lbl.setStyleSheet("color: #6C63FF; font-weight: 600; font-size: 13px; background: transparent; min-width: 30px;")
        self._temp_slider.valueChanged.connect(
            lambda v: self._temp_lbl.setText(f"{v/10:.1f}")
        )
        temp_row.addWidget(self._temp_slider, 1)
        temp_row.addWidget(self._temp_lbl)
        ag.addLayout(temp_row)

        ag.addWidget(self._lbl("Max Tokens"))
        self._max_tokens = QSpinBox()
        self._max_tokens.setRange(256, 32000)
        self._max_tokens.setValue(4096)
        self._max_tokens.setSingleStep(256)
        ag.addWidget(self._max_tokens)

        self._streaming_check = QCheckBox("Enable Streaming (token-by-token response)")
        self._streaming_check.setChecked(True)
        ag.addWidget(self._streaming_check)

        cv.addWidget(ai_group)

        # ── Language / Prompts ────────────────────────────────────────────────
        lang_group = self._make_group("🌐  Language & Output")
        lg = QVBoxLayout(lang_group)
        lg.setSpacing(14)

        lg.addWidget(self._lbl("Default Output Language"))
        self._lang_combo = QComboBox()
        self._lang_combo.addItems(list(LANGUAGE_LABELS.values()))
        lg.addWidget(self._lang_combo)

        cv.addWidget(lang_group)

        # ── TTS Settings ──────────────────────────────────────────────────────
        tts_group = self._make_group("🔊  Text-to-Speech")
        tg = QVBoxLayout(tts_group)
        tg.setSpacing(14)

        tg.addWidget(self._lbl("Speech Rate (words/min)"))
        rate_row = QHBoxLayout()
        self._tts_rate = QSlider(Qt.Orientation.Horizontal)
        self._tts_rate.setRange(80, 300)
        self._tts_rate.setValue(175)
        self._tts_rate_lbl = QLabel("175")
        self._tts_rate_lbl.setStyleSheet("color: #6C63FF; font-weight: 600; font-size: 13px; background: transparent; min-width: 35px;")
        self._tts_rate.valueChanged.connect(lambda v: self._tts_rate_lbl.setText(str(v)))
        rate_row.addWidget(self._tts_rate, 1)
        rate_row.addWidget(self._tts_rate_lbl)
        tg.addLayout(rate_row)

        tg.addWidget(self._lbl("Volume"))
        vol_row = QHBoxLayout()
        self._tts_vol = QSlider(Qt.Orientation.Horizontal)
        self._tts_vol.setRange(0, 100)
        self._tts_vol.setValue(100)
        self._tts_vol_lbl = QLabel("100%")
        self._tts_vol_lbl.setStyleSheet("color: #6C63FF; font-weight: 600; font-size: 13px; background: transparent; min-width: 40px;")
        self._tts_vol.valueChanged.connect(lambda v: self._tts_vol_lbl.setText(f"{v}%"))
        vol_row.addWidget(self._tts_vol, 1)
        vol_row.addWidget(self._tts_vol_lbl)
        tg.addLayout(vol_row)

        tg.addWidget(self._lbl("Voice"))
        self._voice_combo = QComboBox()
        self._voice_combo.addItem("Default")
        tg.addWidget(self._voice_combo)

        cv.addWidget(tts_group)

        # ── Appearance ────────────────────────────────────────────────────────
        ui_group = self._make_group("🎨  Appearance")
        ug = QVBoxLayout(ui_group)
        ug.setSpacing(14)
        ug.addWidget(self._lbl("Theme"))
        self._theme_combo = QComboBox()
        self._theme_combo.addItems(["Dark (Default)", "Light (Coming Soon)"])
        ug.addWidget(self._theme_combo)
        cv.addWidget(ui_group)

        cv.addStretch()
        scroll.setWidget(container)
        root.addWidget(scroll, 1)

        # ── Save Button ───────────────────────────────────────────────────────
        save_btn = QPushButton("  💾  Save Settings")
        save_btn.setObjectName("primaryBtn")
        save_btn.setMinimumHeight(46)
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        save_btn.clicked.connect(self._on_save)
        root.addSpacing(16)
        root.addWidget(save_btn)

    def _make_group(self, title: str) -> QGroupBox:
        g = QGroupBox(title)
        g.setStyleSheet("""
            QGroupBox {
                border: 1px solid #2A2A3A;
                border-radius: 12px;
                margin-top: 18px;
                padding: 16px;
                color: #9090A0;
                font-size: 12px;
                font-weight: 600;
                letter-spacing: 0.5px;
                background: #1A1A24;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                top: -9px;
                padding: 0 8px;
                background: #0F0F13;
                color: #E8E8F0;
                font-size: 13px;
            }
        """)
        return g

    def _lbl(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setStyleSheet("font-size: 12px; font-weight: 600; color: #9090A0; background: transparent;")
        return lbl

    def _on_save(self) -> None:
        api_key = self._api_key_input.text().strip()
        if api_key:
            self.api_key_changed.emit(api_key)

        lang_label = self._lang_combo.currentText()
        lang_code = "en"
        for code, label in LANGUAGE_LABELS.items():
            if label == lang_label:
                lang_code = code.value
                break

        self.save_requested.emit({
            "openai_model": self._model_combo.currentText(),
            "openai_temperature": self._temp_slider.value() / 10,
            "openai_max_tokens": self._max_tokens.value(),
            "openai_streaming": self._streaming_check.isChecked(),
            "language": lang_code,
            "tts_rate": self._tts_rate.value(),
            "tts_volume": self._tts_vol.value() / 100,
            "tts_voice_index": self._voice_combo.currentIndex(),
        })

    def load_settings(self, s) -> None:
        """Populate UI from a SettingsORM object."""
        if s.openai_model in AI_MODELS:
            self._model_combo.setCurrentText(s.openai_model)
        self._temp_slider.setValue(int(s.openai_temperature * 10))
        self._max_tokens.setValue(s.openai_max_tokens)
        self._streaming_check.setChecked(s.openai_streaming)
        self._tts_rate.setValue(s.tts_rate)
        self._tts_vol.setValue(int(s.tts_volume * 100))

    def set_voices(self, voices: list[str]) -> None:
        self._voice_combo.clear()
        self._voice_combo.addItems(voices)
