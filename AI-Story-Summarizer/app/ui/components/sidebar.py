"""
Sidebar navigation component.
"""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QFont, QColor
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QSpacerItem, QSizePolicy, QFrame,
)

from config.constants import SIDEBAR_ITEMS, NavPage


class NavButton(QPushButton):
    """Single sidebar navigation button."""

    def __init__(self, label: str, icon_text: str = "●", parent=None):
        super().__init__(parent)
        self.setObjectName("navButton")
        self._label = label
        self._icon_text = icon_text
        self._active = False

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 0, 14, 0)
        layout.setSpacing(12)

        # Icon label (using Unicode/emoji as fallback)
        self._icon_lbl = QLabel(self._get_icon())
        self._icon_lbl.setFixedSize(20, 20)
        self._icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._icon_lbl.setFont(QFont("Segoe UI Symbol", 14))
        self._icon_lbl.setStyleSheet("color: inherit; background: transparent;")

        # Text label
        self._text_lbl = QLabel(label)
        self._text_lbl.setFont(QFont("Segoe UI", 13, QFont.Weight.Medium))
        self._text_lbl.setStyleSheet("color: inherit; background: transparent;")

        layout.addWidget(self._icon_lbl)
        layout.addWidget(self._text_lbl, 1)

        self.setMinimumHeight(44)
        self.setCheckable(False)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def _get_icon(self) -> str:
        icons = {
            "dashboard":   "⊞",
            "auto_stories":"📖",
            "chat":        "💬",
            "history":     "🕐",
            "favorite":    "⭐",
            "settings":    "⚙",
            "article":     "📋",
        }
        return icons.get(self._icon_text, "●")

    def set_active(self, active: bool) -> None:
        self._active = active
        self.setProperty("active", "true" if active else "false")
        self.style().unpolish(self)
        self.style().polish(self)
        if active:
            self._icon_lbl.setStyleSheet("color: #6C63FF; background: transparent;")
            self._text_lbl.setStyleSheet("color: #6C63FF; background: transparent; font-weight: 600;")
        else:
            self._icon_lbl.setStyleSheet("color: #9090A0; background: transparent;")
            self._text_lbl.setStyleSheet("color: #9090A0; background: transparent; font-weight: 500;")


class Sidebar(QWidget):
    """Application sidebar with navigation buttons."""

    page_changed = Signal(NavPage)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(220)
        self._buttons: dict[NavPage, NavButton] = {}
        self._current_page: NavPage = NavPage.DASHBOARD
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 0, 12, 16)
        layout.setSpacing(2)

        # ── Logo ──────────────────────────────────────────────────────────────
        logo_widget = QWidget()
        logo_widget.setFixedHeight(70)
        logo_layout = QHBoxLayout(logo_widget)
        logo_layout.setContentsMargins(4, 0, 0, 0)
        logo_layout.setSpacing(10)

        logo_icon = QLabel("🎬")
        logo_icon.setFont(QFont("Segoe UI", 20))
        logo_icon.setStyleSheet("background: transparent;")

        logo_text = QLabel("AI Stories")
        logo_text.setObjectName("appName")
        logo_text.setStyleSheet("""
            font-size: 17px;
            font-weight: 700;
            color: #6C63FF;
            background: transparent;
        """)

        logo_layout.addWidget(logo_icon)
        logo_layout.addWidget(logo_text, 1)
        layout.addWidget(logo_widget)

        # ── Separator ─────────────────────────────────────────────────────────
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background: #1E1E28; border: none; max-height: 1px;")
        layout.addWidget(sep)
        layout.addSpacing(8)

        # ── Nav Section Label ─────────────────────────────────────────────────
        nav_label = QLabel("NAVIGATION")
        nav_label.setStyleSheet("""
            color: #3A3A5A;
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 1.5px;
            padding: 0 6px;
            background: transparent;
        """)
        layout.addWidget(nav_label)
        layout.addSpacing(4)

        # ── Nav Buttons ───────────────────────────────────────────────────────
        for label, icon, page in SIDEBAR_ITEMS:
            btn = NavButton(label, icon)
            btn.clicked.connect(lambda _, p=page: self._on_nav_click(p))
            self._buttons[page] = btn
            layout.addWidget(btn)

        layout.addStretch()

        # ── Bottom divider ────────────────────────────────────────────────────
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.HLine)
        sep2.setStyleSheet("background: #1E1E28; border: none; max-height: 1px;")
        layout.addWidget(sep2)
        layout.addSpacing(8)

        # ── Version ───────────────────────────────────────────────────────────
        ver = QLabel("v1.0.0")
        ver.setStyleSheet("color: #3A3A5A; font-size: 11px; padding: 0 8px; background: transparent;")
        layout.addWidget(ver)

        # Set initial active
        self._set_active(NavPage.DASHBOARD)

    def _on_nav_click(self, page: NavPage) -> None:
        self._set_active(page)
        self.page_changed.emit(page)

    def _set_active(self, page: NavPage) -> None:
        for p, btn in self._buttons.items():
            btn.set_active(p == page)
        self._current_page = page

    def navigate_to(self, page: NavPage) -> None:
        """Programmatically navigate to a page."""
        self._set_active(page)
