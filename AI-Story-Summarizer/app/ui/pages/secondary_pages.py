"""History, Favorites, Logs pages."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QScrollArea, QFrame,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QComboBox, QSizePolicy,
)

from app.ui.components.widgets import SummaryCard


# ── History Page ──────────────────────────────────────────────────────────────

class HistoryPage(QWidget):
    open_summary = Signal(int)
    delete_summary = Signal(int)
    toggle_favorite = Signal(int, bool)
    clear_all = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(20)

        # Header
        header = QHBoxLayout()
        col = QVBoxLayout()
        col.setSpacing(2)
        title = QLabel("🕐 History")
        title.setStyleSheet("font-size: 24px; font-weight: 700; color: #E8E8F0; background: transparent;")
        sub = QLabel("All your previous summaries")
        sub.setStyleSheet("font-size: 13px; color: #9090A0; background: transparent;")
        col.addWidget(title)
        col.addWidget(sub)
        header.addLayout(col)
        header.addStretch()

        clear_btn = QPushButton("🗑 Clear All")
        clear_btn.setObjectName("secondaryBtn")
        clear_btn.setFixedSize(110, 36)
        clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_btn.clicked.connect(self.clear_all.emit)
        header.addWidget(clear_btn)
        layout.addLayout(header)

        # Search bar
        self._search = QLineEdit()
        self._search.setPlaceholderText("🔍  Search history...")
        self._search.setMinimumHeight(40)
        self._search.textChanged.connect(self._filter)
        layout.addWidget(self._search)

        # Scroll area for cards
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea { background: transparent; border: none; }")
        self._container = QWidget()
        self._container.setStyleSheet("background: transparent;")
        self._cards_layout = QVBoxLayout(self._container)
        self._cards_layout.setSpacing(10)
        self._cards_layout.setContentsMargins(0, 0, 4, 0)
        self._empty_lbl = QLabel("No history yet. Summaries will appear here after you generate them.")
        self._empty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._empty_lbl.setStyleSheet("color: #606070; font-size: 14px; padding: 60px; background: transparent;")
        self._cards_layout.addWidget(self._empty_lbl)
        self._cards_layout.addStretch()
        scroll.setWidget(self._container)
        layout.addWidget(scroll, 1)

        self._all_cards: list[tuple[SummaryCard, dict]] = []

    def load_summaries(self, summaries: list) -> None:
        # Remove only SummaryCard widgets — never touch self._empty_lbl
        for i in reversed(range(self._cards_layout.count())):
            item = self._cards_layout.itemAt(i)
            if item and item.widget() and item.widget() is not self._empty_lbl:
                w = self._cards_layout.takeAt(i).widget()
                w.deleteLater()
            elif item and item.spacerItem():
                self._cards_layout.takeAt(i)
        self._all_cards.clear()

        if not summaries:
            self._empty_lbl.show()
            self._cards_layout.addStretch()
            return

        self._empty_lbl.hide()
        for s in summaries:
            card = SummaryCard(
                summary_id=s.id, title=s.title,
                content_type=s.content_type, summary_type=s.summary_type,
                preview=s.output_text[:200], is_favorite=s.is_favorite,
            )
            card.clicked.connect(self.open_summary.emit)
            card.delete_requested.connect(self.delete_summary.emit)
            card.favorite_toggled.connect(self.toggle_favorite.emit)
            self._cards_layout.addWidget(card)
            self._all_cards.append((card, {"title": s.title}))
        self._cards_layout.addStretch()

    def _filter(self, query: str) -> None:
        query = query.lower()
        for card, meta in self._all_cards:
            card.setVisible(not query or query in meta["title"].lower())


# ── Favorites Page ────────────────────────────────────────────────────────────

class FavoritesPage(QWidget):
    open_summary = Signal(int)
    remove_favorite = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(20)

        title = QLabel("⭐ Favorites")
        title.setStyleSheet("font-size: 24px; font-weight: 700; color: #E8E8F0; background: transparent;")
        sub = QLabel("Your bookmarked summaries")
        sub.setStyleSheet("font-size: 13px; color: #9090A0; background: transparent;")
        layout.addWidget(title)
        layout.addWidget(sub)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea { background: transparent; border: none; }")
        self._container = QWidget()
        self._container.setStyleSheet("background: transparent;")
        self._cards_layout = QVBoxLayout(self._container)
        self._cards_layout.setSpacing(10)
        self._cards_layout.setContentsMargins(0, 0, 4, 0)
        self._empty_lbl = QLabel("No favorites yet.\nStar a summary to add it here.")
        self._empty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._empty_lbl.setStyleSheet("color: #606070; font-size: 14px; padding: 60px; background: transparent;")
        self._cards_layout.addWidget(self._empty_lbl)
        self._cards_layout.addStretch()
        scroll.setWidget(self._container)
        layout.addWidget(scroll, 1)

    def load_favorites(self, summaries: list) -> None:
        # Remove only SummaryCard widgets — never touch self._empty_lbl
        for i in reversed(range(self._cards_layout.count())):
            item = self._cards_layout.itemAt(i)
            if item and item.widget() and item.widget() is not self._empty_lbl:
                w = self._cards_layout.takeAt(i).widget()
                w.deleteLater()
            elif item and item.spacerItem():
                self._cards_layout.takeAt(i)

        if not summaries:
            self._empty_lbl.show()
            self._cards_layout.addStretch()
            return

        self._empty_lbl.hide()
        for s in summaries:
            card = SummaryCard(
                summary_id=s.id, title=s.title,
                content_type=s.content_type, summary_type=s.summary_type,
                preview=s.output_text[:200], is_favorite=True,
            )
            card.clicked.connect(self.open_summary.emit)
            card.favorite_toggled.connect(lambda sid, fav: self.remove_favorite.emit(sid))
            self._cards_layout.addWidget(card)
        self._cards_layout.addStretch()


# ── Logs Page ─────────────────────────────────────────────────────────────────

class LogsPage(QWidget):
    clear_logs = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(16)

        # Header
        header = QHBoxLayout()
        col = QVBoxLayout()
        col.setSpacing(2)
        title = QLabel("📋 Logs")
        title.setStyleSheet("font-size: 24px; font-weight: 700; color: #E8E8F0; background: transparent;")
        sub = QLabel("Application activity log")
        sub.setStyleSheet("font-size: 13px; color: #9090A0; background: transparent;")
        col.addWidget(title)
        col.addWidget(sub)
        header.addLayout(col)
        header.addStretch()

        # Level filter
        self._level_filter = QComboBox()
        self._level_filter.addItems(["All", "INFO", "SUCCESS", "WARNING", "ERROR"])
        self._level_filter.currentTextChanged.connect(self._apply_filter)
        header.addWidget(self._level_filter)

        clear_btn = QPushButton("🗑 Clear Logs")
        clear_btn.setObjectName("secondaryBtn")
        clear_btn.setFixedSize(110, 36)
        clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_btn.clicked.connect(self.clear_logs.emit)
        header.addWidget(clear_btn)
        layout.addLayout(header)

        # Table
        self._table = QTableWidget(0, 4)
        self._table.setHorizontalHeaderLabels(["Level", "Source", "Message", "Time"])
        self._table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setAlternatingRowColors(True)
        self._table.setStyleSheet("""
            QTableWidget { alternate-background-color: #16161C; }
        """)
        self._table.verticalHeader().setVisible(False)
        layout.addWidget(self._table, 1)

    LEVEL_COLORS = {
        "INFO":    "#9090A0",
        "SUCCESS": "#00D4A3",
        "WARNING": "#FFB347",
        "ERROR":   "#FF5F7E",
        "DEBUG":   "#606070",
    }

    def load_logs(self, logs: list) -> None:
        self._all_rows = []
        self._table.setRowCount(0)
        for log in logs:
            row = self._table.rowCount()
            self._table.insertRow(row)
            level_item = QTableWidgetItem(log.level)
            color = self.LEVEL_COLORS.get(log.level, "#9090A0")
            from PySide6.QtGui import QColor
            level_item.setForeground(QColor(color))
            self._table.setItem(row, 0, level_item)
            self._table.setItem(row, 1, QTableWidgetItem(log.source or "app"))
            self._table.setItem(row, 2, QTableWidgetItem(log.message))
            ts = log.created_at.strftime("%H:%M:%S") if log.created_at else ""
            self._table.setItem(row, 3, QTableWidgetItem(ts))
            self._all_rows.append((row, log.level))

    def _apply_filter(self, level: str) -> None:
        for row in range(self._table.rowCount()):
            item = self._table.item(row, 0)
            if not item:
                continue
            if level == "All" or item.text() == level:
                self._table.setRowHidden(row, False)
            else:
                self._table.setRowHidden(row, True)
