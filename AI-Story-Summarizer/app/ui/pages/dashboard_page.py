"""
Dashboard Page — Shows stats cards and recent summaries.
"""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QScrollArea, QGridLayout, QFrame, QPushButton,
)

from app.ui.components.widgets import StatCard, SummaryCard


class DashboardPage(QWidget):
    """Dashboard with stats and recent summaries."""

    navigate_to_summarizer = Signal()
    open_summary = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._stats = {"total": 0, "favorites": 0, "today": 0, "languages": 0}
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(24)

        # ── Welcome Header ────────────────────────────────────────────────────
        header = QHBoxLayout()
        col = QVBoxLayout()
        col.setSpacing(4)

        welcome = QLabel("Welcome back! 👋")
        welcome.setStyleSheet("font-size: 26px; font-weight: 700; color: #E8E8F0; background: transparent;")
        sub = QLabel("Here's what's happening with your stories today.")
        sub.setStyleSheet("font-size: 14px; color: #9090A0; background: transparent;")
        col.addWidget(welcome)
        col.addWidget(sub)

        new_btn = QPushButton("  ✨  New Summary")
        new_btn.setObjectName("primaryBtn")
        new_btn.setFixedSize(160, 42)
        new_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        new_btn.clicked.connect(self.navigate_to_summarizer.emit)

        header.addLayout(col)
        header.addStretch()
        header.addWidget(new_btn)
        layout.addLayout(header)

        # ── Stats Row ─────────────────────────────────────────────────────────
        self._stats_row = QHBoxLayout()
        self._stats_row.setSpacing(16)
        self._card_total    = StatCard("Total Summaries", "0",  "📚", "#6C63FF")
        self._card_fav      = StatCard("Favorites",       "0",  "⭐", "#FFB347")
        self._card_today    = StatCard("Today",           "0",  "📅", "#00D4A3")
        self._card_langs    = StatCard("Languages Used",  "0",  "🌐", "#5BBFFF")

        for card in [self._card_total, self._card_fav, self._card_today, self._card_langs]:
            self._stats_row.addWidget(card)
        layout.addLayout(self._stats_row)

        # ── Recent Summaries ──────────────────────────────────────────────────
        row2 = QHBoxLayout()
        recent_lbl = QLabel("Recent Summaries")
        recent_lbl.setStyleSheet("font-size: 16px; font-weight: 600; color: #E8E8F0; background: transparent;")
        see_all_btn = QPushButton("See All →")
        see_all_btn.setObjectName("secondaryBtn")
        see_all_btn.setFixedSize(90, 32)
        see_all_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        row2.addWidget(recent_lbl)
        row2.addStretch()
        row2.addWidget(see_all_btn)
        layout.addLayout(row2)

        # Scrollable grid of summary cards
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea { background: transparent; border: none; }")

        self._cards_container = QWidget()
        self._cards_container.setStyleSheet("background: transparent;")
        self._cards_layout = QVBoxLayout(self._cards_container)
        self._cards_layout.setSpacing(12)
        self._cards_layout.setContentsMargins(0, 0, 0, 0)

        # Empty state
        self._empty_lbl = QLabel("No summaries yet.\nClick '✨ New Summary' to get started!")
        self._empty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._empty_lbl.setStyleSheet("""
            color: #606070;
            font-size: 15px;
            padding: 60px;
            background: transparent;
        """)
        self._cards_layout.addWidget(self._empty_lbl)
        self._cards_layout.addStretch()

        scroll.setWidget(self._cards_container)
        layout.addWidget(scroll, 1)

    def update_stats(self, total: int, favorites: int, today: int, languages: int) -> None:
        self._card_total.update_value(str(total))
        self._card_fav.update_value(str(favorites))
        self._card_today.update_value(str(today))
        self._card_langs.update_value(str(languages))

    def load_recent_summaries(self, summaries: list) -> None:
        # Clear existing cards
        while self._cards_layout.count():
            item = self._cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not summaries:
            self._cards_layout.addWidget(self._empty_lbl)
            self._cards_layout.addStretch()
            self._empty_lbl.show()
            return

        self._empty_lbl.hide()
        for s in summaries:
            card = SummaryCard(
                summary_id=s.id,
                title=s.title,
                content_type=s.content_type,
                summary_type=s.summary_type,
                preview=s.output_text[:200],
                is_favorite=s.is_favorite,
            )
            card.clicked.connect(self.open_summary.emit)
            self._cards_layout.addWidget(card)
        self._cards_layout.addStretch()
