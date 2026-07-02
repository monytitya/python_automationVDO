"""Top bar component: search, notifications, user avatar."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QFont, QColor
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QLineEdit, QPushButton, QLabel, QSizePolicy,
)


class SearchBar(QLineEdit):
    """Global search input in the top bar."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setPlaceholderText("  🔍  Search movies, stories, characters...")
        self.setFixedHeight(38)
        self.setMinimumWidth(300)
        self.setMaximumWidth(500)
        self.setStyleSheet("""
            QLineEdit {
                background-color: #1A1A24;
                border: 1px solid #2A2A3A;
                border-radius: 19px;
                padding: 0 16px;
                color: #E8E8F0;
                font-size: 13px;
            }
            QLineEdit:focus {
                border-color: #6C63FF;
                background-color: #16161C;
            }
        """)


class TopBar(QWidget):
    """Top application bar with search, notifications, user info."""

    search_submitted = Signal(str)
    settings_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("topBar")
        self.setFixedHeight(64)
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 0, 24, 0)
        layout.setSpacing(12)

        # ── Page Title (dynamic) ──────────────────────────────────────────────
        self._page_title = QLabel("Dashboard")
        self._page_title.setObjectName("pageTitle")
        self._page_title.setStyleSheet("""
            font-size: 20px;
            font-weight: 700;
            color: #E8E8F0;
            background: transparent;
        """)
        layout.addWidget(self._page_title)
        layout.addStretch()

        # ── Search ────────────────────────────────────────────────────────────
        self._search = SearchBar()
        self._search.returnPressed.connect(lambda: self.search_submitted.emit(self._search.text()))
        layout.addWidget(self._search)
        layout.addSpacing(8)

        # ── Notification bell ─────────────────────────────────────────────────
        self._notif_btn = self._make_icon_btn("🔔", "Notifications")
        layout.addWidget(self._notif_btn)

        # ── Settings shortcut ─────────────────────────────────────────────────
        self._settings_btn = self._make_icon_btn("⚙", "Settings")
        self._settings_btn.clicked.connect(self.settings_clicked.emit)
        layout.addWidget(self._settings_btn)

        # ── User avatar ───────────────────────────────────────────────────────
        avatar = QLabel("👤")
        avatar.setFixedSize(38, 38)
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar.setFont(QFont("Segoe UI", 16))
        avatar.setStyleSheet("""
            background-color: rgba(108,99,255,0.2);
            border: 1px solid rgba(108,99,255,0.4);
            border-radius: 19px;
            color: #6C63FF;
        """)
        avatar.setCursor(Qt.CursorShape.PointingHandCursor)
        layout.addWidget(avatar)

    def _make_icon_btn(self, icon: str, tooltip: str = "") -> QPushButton:
        btn = QPushButton(icon)
        btn.setObjectName("iconBtn")
        btn.setFixedSize(38, 38)
        btn.setToolTip(tooltip)
        btn.setFont(QFont("Segoe UI Symbol", 14))
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet("""
            QPushButton {
                background-color: #1A1A24;
                border: 1px solid #2A2A3A;
                border-radius: 8px;
                color: #9090A0;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #252535;
                color: #E8E8F0;
                border-color: #3A3A5A;
            }
        """)
        return btn

    def set_page_title(self, title: str) -> None:
        self._page_title.setText(title)

    def get_search_text(self) -> str:
        return self._search.text()
