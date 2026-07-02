"""Reusable UI components: StatCard, SummaryCard, ChatBubble, Toast, TypingIndicator."""
from __future__ import annotations

from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QRect, Signal, QSize
from PySide6.QtGui import QFont, QColor, QPainter, QPen, QBrush, QLinearGradient
from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QWidget,
    QGraphicsDropShadowEffect, QSizePolicy,
)


# ── Stat Card ─────────────────────────────────────────────────────────────────

class StatCard(QFrame):
    """Dashboard statistic card with icon, value, and label."""

    def __init__(self, title: str, value: str, icon: str, color: str = "#6C63FF", parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setMinimumSize(160, 110)
        self._color = color

        # Drop shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 80))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(8)

        # Icon + value row
        top_row = QHBoxLayout()
        top_row.setSpacing(0)

        val_lbl = QLabel(value)
        val_lbl.setStyleSheet(f"""
            font-size: 32px;
            font-weight: 700;
            color: {color};
            background: transparent;
        """)
        val_lbl.setObjectName("statValue")

        icon_lbl = QLabel(icon)
        icon_lbl.setFont(QFont("Segoe UI Symbol", 22))
        icon_lbl.setStyleSheet(f"color: {color}; background: transparent; opacity: 0.7;")
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)

        top_row.addWidget(val_lbl)
        top_row.addStretch()
        top_row.addWidget(icon_lbl)

        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("font-size: 12px; color: #9090A0; font-weight: 500; background: transparent;")

        layout.addLayout(top_row)
        layout.addWidget(title_lbl)
        layout.addStretch()

        self.setStyleSheet(f"""
            QFrame#card {{
                background-color: #1A1A24;
                border: 1px solid #2A2A3A;
                border-radius: 16px;
            }}
            QFrame#card:hover {{
                border-color: {color};
                background-color: #1E1E2E;
            }}
        """)

    def update_value(self, value: str) -> None:
        for child in self.findChildren(QLabel):
            if child.objectName() == "statValue":
                child.setText(value)
                break


# ── Summary Card ──────────────────────────────────────────────────────────────

class SummaryCard(QFrame):
    """Card showing a summary history item."""

    clicked = Signal(int)    # Emits summary_id
    favorite_toggled = Signal(int, bool)
    delete_requested = Signal(int)

    def __init__(self, summary_id: int, title: str, content_type: str,
                 summary_type: str, preview: str, language: str = "en",
                 is_favorite: bool = False, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self._summary_id = summary_id
        self._is_favorite = is_favorite
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 60))
        shadow.setOffset(0, 2)
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(8)

        # ── Header ────────────────────────────────────────────────────────────
        header = QHBoxLayout()
        type_badge = QLabel(f" {content_type} ")
        type_badge.setStyleSheet("""
            background: rgba(108,99,255,0.2);
            color: #6C63FF;
            border-radius: 6px;
            font-size: 10px;
            font-weight: 600;
            padding: 2px 6px;
        """)

        summary_badge = QLabel(f" {summary_type} ")
        summary_badge.setStyleSheet("""
            background: rgba(0,212,163,0.15);
            color: #00D4A3;
            border-radius: 6px;
            font-size: 10px;
            font-weight: 600;
            padding: 2px 6px;
        """)

        fav_btn = QPushButton("⭐" if is_favorite else "☆")
        fav_btn.setObjectName("iconBtn")
        fav_btn.setFixedSize(28, 28)
        fav_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        fav_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; font-size: 14px; }
            QPushButton:hover { color: #FFB347; }
        """)
        fav_btn.clicked.connect(lambda: self.favorite_toggled.emit(self._summary_id, not self._is_favorite))

        del_btn = QPushButton("🗑")
        del_btn.setObjectName("iconBtn")
        del_btn.setFixedSize(28, 28)
        del_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        del_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; font-size: 12px; }
            QPushButton:hover { color: #FF5F7E; }
        """)
        del_btn.clicked.connect(lambda: self.delete_requested.emit(self._summary_id))

        header.addWidget(type_badge)
        header.addWidget(summary_badge)
        header.addStretch()
        header.addWidget(fav_btn)
        header.addWidget(del_btn)

        # ── Title ─────────────────────────────────────────────────────────────
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("""
            font-size: 14px;
            font-weight: 600;
            color: #E8E8F0;
            background: transparent;
        """)
        title_lbl.setWordWrap(True)

        # ── Preview ───────────────────────────────────────────────────────────
        preview_lbl = QLabel(preview[:180] + ("..." if len(preview) > 180 else ""))
        preview_lbl.setStyleSheet("font-size: 12px; color: #9090A0; background: transparent;")
        preview_lbl.setWordWrap(True)

        layout.addLayout(header)
        layout.addWidget(title_lbl)
        layout.addWidget(preview_lbl)

        self.setStyleSheet("""
            QFrame#card {
                background-color: #1A1A24;
                border: 1px solid #2A2A3A;
                border-radius: 14px;
            }
            QFrame#card:hover {
                border-color: #6C63FF;
                background-color: #1E1E2E;
            }
        """)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self._summary_id)
        super().mousePressEvent(event)


# ── Chat Bubble ───────────────────────────────────────────────────────────────

class ChatBubble(QFrame):
    """A single chat message bubble."""

    def __init__(self, text: str, role: str = "user", parent=None):
        super().__init__(parent)
        self._role = role

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 4)
        layout.setSpacing(10)

        # Message bubble
        bubble = QLabel(text)
        bubble.setWordWrap(True)
        bubble.setTextFormat(Qt.TextFormat.MarkdownText)
        bubble.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        if role == "user":
            bubble.setStyleSheet("""
                background: rgba(108,99,255,0.2);
                border: 1px solid rgba(108,99,255,0.3);
                border-radius: 14px 14px 4px 14px;
                padding: 12px 16px;
                color: #E8E8F0;
                font-size: 13px;
                max-width: 500px;
            """)
            layout.addStretch()
            layout.addWidget(bubble)
        else:
            avatar = QLabel("🤖")
            avatar.setFixedSize(32, 32)
            avatar.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignCenter)
            avatar.setStyleSheet("""
                background: rgba(0,212,163,0.15);
                border-radius: 16px;
                font-size: 15px;
                padding: 4px;
            """)
            bubble.setStyleSheet("""
                background: #1A1A24;
                border: 1px solid #2A2A3A;
                border-radius: 4px 14px 14px 14px;
                padding: 12px 16px;
                color: #E8E8F0;
                font-size: 13px;
            """)
            layout.addWidget(avatar)
            layout.addWidget(bubble, 1)
            layout.addStretch()

    def update_text(self, text: str) -> None:
        for child in self.findChildren(QLabel):
            if "border-radius" in child.styleSheet() and "background" in child.styleSheet():
                child.setText(text)
                break


# ── Typing Indicator ──────────────────────────────────────────────────────────

class TypingIndicator(QWidget):
    """Animated 'AI is typing...' indicator with bouncing dots."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._dots = 0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._animate)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(8)

        avatar = QLabel("🤖")
        avatar.setFixedSize(32, 32)
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar.setStyleSheet("background: rgba(0,212,163,0.15); border-radius: 16px; font-size: 15px;")

        self._label = QLabel("AI is thinking")
        self._label.setStyleSheet("""
            background: #1A1A24;
            border: 1px solid #2A2A3A;
            border-radius: 14px;
            padding: 10px 16px;
            color: #9090A0;
            font-size: 13px;
            font-style: italic;
        """)

        layout.addWidget(avatar)
        layout.addWidget(self._label)
        layout.addStretch()

    def start(self) -> None:
        self._timer.start(400)
        self.show()

    def stop(self) -> None:
        self._timer.stop()
        self.hide()

    def _animate(self) -> None:
        self._dots = (self._dots + 1) % 4
        self._label.setText("AI is thinking" + "." * self._dots)


# ── Toast Notification ────────────────────────────────────────────────────────

class ToastNotification(QFrame):
    """Temporary toast popup notification."""

    TYPE_COLORS = {
        "success": "#00D4A3",
        "error":   "#FF5F7E",
        "warning": "#FFB347",
        "info":    "#5BBFFF",
    }
    TYPE_ICONS = {
        "success": "✅",
        "error":   "❌",
        "warning": "⚠️",
        "info":    "ℹ️",
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("toast")
        self.hide()
        self.setFixedWidth(360)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)

        self._icon_lbl = QLabel()
        self._icon_lbl.setFont(QFont("Segoe UI Symbol", 16))
        self._icon_lbl.setFixedWidth(24)

        self._msg_lbl = QLabel()
        self._msg_lbl.setWordWrap(True)
        self._msg_lbl.setStyleSheet("font-size: 13px; color: #E8E8F0; background: transparent;")

        layout.addWidget(self._icon_lbl)
        layout.addWidget(self._msg_lbl, 1)

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.hide)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(25)
        shadow.setColor(QColor(0, 0, 0, 120))
        shadow.setOffset(0, 6)
        self.setGraphicsEffect(shadow)

    def show_message(self, message: str, toast_type: str = "info", duration: int = 3500) -> None:
        color = self.TYPE_COLORS.get(toast_type, "#5BBFFF")
        icon = self.TYPE_ICONS.get(toast_type, "ℹ️")

        self._icon_lbl.setText(icon)
        self._msg_lbl.setText(message)
        self.setStyleSheet(f"""
            QFrame#toast {{
                background-color: #1E1E2E;
                border: 1px solid {color};
                border-left: 4px solid {color};
                border-radius: 10px;
            }}
        """)

        # Position bottom-right of parent
        if self.parent():
            pw = self.parent().width()
            ph = self.parent().height()
            self.move(pw - self.width() - 24, ph - self.height() - 24)

        self.show()
        self.raise_()
        self._timer.start(duration)
