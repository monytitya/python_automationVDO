"""
Animated splash screen shown during app startup.
"""
from __future__ import annotations

from PySide6.QtCore import Qt, QTimer, QRect
from PySide6.QtGui import QColor, QPainter, QPen, QBrush, QFont, QLinearGradient, QRadialGradient, QPixmap
from PySide6.QtWidgets import QSplashScreen, QApplication


class SplashScreen(QSplashScreen):
    """Modern animated splash screen."""

    def __init__(self):
        # Create a pixmap as the base
        pixmap = QPixmap(600, 380)
        pixmap.fill(QColor("#0F0F13"))
        super().__init__(pixmap, Qt.WindowType.WindowStaysOnTopHint)
        self.setWindowFlags(Qt.WindowType.SplashScreen | Qt.WindowType.FramelessWindowHint)

        self._status = "Initializing..."
        self._progress = 0
        self._dots = 0

        # Animate dots
        self._dot_timer = QTimer(self)
        self._dot_timer.timeout.connect(self._update_dots)
        self._dot_timer.start(400)

        self._repaint_timer = QTimer(self)
        self._repaint_timer.timeout.connect(self.repaint)
        self._repaint_timer.start(50)

    def _update_dots(self):
        self._dots = (self._dots + 1) % 4

    def set_progress(self, value: int, message: str = "") -> None:
        self._progress = value
        if message:
            self._status = message
        QApplication.processEvents()

    def drawContents(self, painter: QPainter) -> None:
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Background gradient
        bg = QLinearGradient(0, 0, 600, 380)
        bg.setColorAt(0.0, QColor("#0F0F13"))
        bg.setColorAt(1.0, QColor("#0C0C1A"))
        painter.fillRect(0, 0, 600, 380, bg)

        # Glow circle behind logo
        glow = QRadialGradient(300, 160, 120)
        glow.setColorAt(0.0, QColor(108, 99, 255, 60))
        glow.setColorAt(1.0, QColor(108, 99, 255, 0))
        painter.fillRect(0, 0, 600, 380, glow)

        # Logo icon (circle)
        painter.setPen(Qt.PenStyle.NoPen)
        grad = QLinearGradient(240, 100, 360, 200)
        grad.setColorAt(0.0, QColor("#6C63FF"))
        grad.setColorAt(1.0, QColor("#A855F7"))
        painter.setBrush(QBrush(grad))
        painter.drawEllipse(265, 100, 70, 70)

        # Book/play icon inside circle
        painter.setPen(QPen(QColor("white"), 2))
        painter.setBrush(QBrush(QColor("white")))
        # Simple triangle (play symbol)
        painter.drawRoundedRect(281, 118, 10, 30, 2, 2)
        painter.drawRoundedRect(299, 118, 10, 30, 2, 2)

        # App name
        font = QFont("Segoe UI", 28, QFont.Weight.Bold)
        painter.setFont(font)
        grad2 = QLinearGradient(150, 195, 450, 220)
        grad2.setColorAt(0.0, QColor("#6C63FF"))
        grad2.setColorAt(1.0, QColor("#A855F7"))
        painter.setPen(QPen(QColor("#6C63FF")))
        painter.drawText(QRect(0, 188, 600, 50), Qt.AlignmentFlag.AlignCenter, "AI Story Summarizer")

        # Tagline
        font2 = QFont("Segoe UI", 11)
        painter.setFont(font2)
        painter.setPen(QPen(QColor("#9090A0")))
        painter.drawText(QRect(0, 240, 600, 30), Qt.AlignmentFlag.AlignCenter,
                         "Summarize Movies · Novels · Anime · Stories")

        # Progress bar background
        bar_x, bar_y, bar_w, bar_h = 80, 300, 440, 5
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor("#1E1E28")))
        painter.drawRoundedRect(bar_x, bar_y, bar_w, bar_h, 3, 3)

        # Progress bar fill
        fill_w = int(bar_w * self._progress / 100)
        if fill_w > 0:
            prog_grad = QLinearGradient(bar_x, 0, bar_x + bar_w, 0)
            prog_grad.setColorAt(0.0, QColor("#6C63FF"))
            prog_grad.setColorAt(1.0, QColor("#A855F7"))
            painter.setBrush(QBrush(prog_grad))
            painter.drawRoundedRect(bar_x, bar_y, fill_w, bar_h, 3, 3)

        # Status text
        dots = "." * self._dots + " " * (3 - self._dots)
        font3 = QFont("Segoe UI", 10)
        painter.setFont(font3)
        painter.setPen(QPen(QColor("#606070")))
        painter.drawText(QRect(0, 315, 600, 25), Qt.AlignmentFlag.AlignCenter,
                         f"{self._status}{dots}")

        # Version
        font4 = QFont("Segoe UI", 9)
        painter.setFont(font4)
        painter.setPen(QPen(QColor("#3A3A5A")))
        painter.drawText(QRect(0, 350, 600, 25), Qt.AlignmentFlag.AlignCenter, "v1.0.0")
