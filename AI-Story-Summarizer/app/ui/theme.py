"""
Complete dark theme QSS stylesheet and color palette.
"""
from __future__ import annotations

# ── Color Palette ─────────────────────────────────────────────────────────────
COLORS = {
    # Backgrounds
    "bg_primary":     "#0F0F13",
    "bg_secondary":   "#16161C",
    "bg_tertiary":    "#1E1E28",
    "bg_card":        "#1A1A24",
    "bg_hover":       "#252535",
    "bg_active":      "#2A2A40",
    "bg_input":       "#13131A",
    "bg_sidebar":     "#0C0C12",

    # Accent / Brand
    "accent":         "#6C63FF",
    "accent_dark":    "#4E45CC",
    "accent_light":   "#8B85FF",
    "accent_glow":    "rgba(108, 99, 255, 0.25)",

    # Status
    "success":        "#00D4A3",
    "warning":        "#FFB347",
    "error":          "#FF5F7E",
    "info":           "#5BBFFF",

    # Text
    "text_primary":   "#E8E8F0",
    "text_secondary": "#9090A0",
    "text_muted":     "#606070",
    "text_accent":    "#6C63FF",

    # Borders
    "border":         "#2A2A3A",
    "border_focus":   "#6C63FF",
    "border_hover":   "#44445A",

    # Gradients (for QSS linear-gradient)
    "gradient_accent_start": "#6C63FF",
    "gradient_accent_end":   "#A855F7",
}

DARK_STYLESHEET = """
/* ═══════════════════════════════════════════════════════
   AI Story Summarizer — Dark Theme
   ═══════════════════════════════════════════════════════ */

/* Global */
* {
    font-family: "Segoe UI", "Inter", sans-serif;
    color: #E8E8F0;
    outline: none;
}

QMainWindow, QWidget#centralWidget {
    background-color: #0F0F13;
}

/* ── Scrollbars ─────────────────────────────────────── */
QScrollBar:vertical {
    background: #0F0F13;
    width: 6px;
    margin: 0;
    border-radius: 3px;
}
QScrollBar::handle:vertical {
    background: #3A3A5A;
    border-radius: 3px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background: #6C63FF;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
QScrollBar:horizontal {
    background: #0F0F13;
    height: 6px;
    margin: 0;
    border-radius: 3px;
}
QScrollBar::handle:horizontal {
    background: #3A3A5A;
    border-radius: 3px;
    min-width: 30px;
}
QScrollBar::handle:horizontal:hover {
    background: #6C63FF;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
}

/* ── Sidebar ────────────────────────────────────────── */
QWidget#sidebar {
    background-color: #0C0C12;
    border-right: 1px solid #1E1E28;
}

QPushButton#navButton {
    background-color: transparent;
    border: none;
    border-radius: 10px;
    color: #9090A0;
    text-align: left;
    padding: 10px 16px;
    font-size: 14px;
    font-weight: 500;
}
QPushButton#navButton:hover {
    background-color: #1E1E28;
    color: #E8E8F0;
}
QPushButton#navButton[active="true"] {
    background-color: rgba(108, 99, 255, 0.15);
    color: #6C63FF;
    border-left: 3px solid #6C63FF;
}

/* ── Top Bar ────────────────────────────────────────── */
QWidget#topBar {
    background-color: #0C0C12;
    border-bottom: 1px solid #1E1E28;
}

/* ── Cards ──────────────────────────────────────────── */
QFrame#card {
    background-color: #1A1A24;
    border: 1px solid #2A2A3A;
    border-radius: 16px;
}
QFrame#card:hover {
    border-color: #3A3A5A;
}

/* ── Input Fields ───────────────────────────────────── */
QLineEdit, QTextEdit, QPlainTextEdit {
    background-color: #13131A;
    border: 1px solid #2A2A3A;
    border-radius: 10px;
    padding: 10px 14px;
    color: #E8E8F0;
    font-size: 14px;
    selection-background-color: rgba(108, 99, 255, 0.4);
}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
    border-color: #6C63FF;
    background-color: #16161C;
}
QLineEdit::placeholder {
    color: #606070;
}

/* ── Combo Box ──────────────────────────────────────── */
QComboBox {
    background-color: #1A1A24;
    border: 1px solid #2A2A3A;
    border-radius: 10px;
    padding: 8px 14px;
    color: #E8E8F0;
    font-size: 13px;
    min-width: 140px;
}
QComboBox:hover {
    border-color: #6C63FF;
}
QComboBox:focus {
    border-color: #6C63FF;
}
QComboBox::drop-down {
    border: none;
    width: 30px;
}
QComboBox::down-arrow {
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #9090A0;
    width: 0;
    height: 0;
    margin-right: 8px;
}
QComboBox QAbstractItemView {
    background-color: #1A1A24;
    border: 1px solid #2A2A3A;
    border-radius: 10px;
    color: #E8E8F0;
    selection-background-color: rgba(108, 99, 255, 0.25);
    padding: 4px;
    outline: none;
}

/* ── Primary Button ─────────────────────────────────── */
QPushButton#primaryBtn {
    background-color: #6C63FF;
    border: none;
    border-radius: 10px;
    color: white;
    font-size: 14px;
    font-weight: 600;
    padding: 10px 24px;
}
QPushButton#primaryBtn:hover {
    background-color: #7D75FF;
}
QPushButton#primaryBtn:pressed {
    background-color: #5A52DD;
}
QPushButton#primaryBtn:disabled {
    background-color: #3A3A5A;
    color: #606070;
}

/* ── Secondary Button ───────────────────────────────── */
QPushButton#secondaryBtn {
    background-color: transparent;
    border: 1px solid #2A2A3A;
    border-radius: 10px;
    color: #E8E8F0;
    font-size: 13px;
    font-weight: 500;
    padding: 8px 18px;
}
QPushButton#secondaryBtn:hover {
    background-color: #1E1E28;
    border-color: #6C63FF;
    color: #6C63FF;
}
QPushButton#secondaryBtn:pressed {
    background-color: rgba(108, 99, 255, 0.15);
}

/* ── Icon Buttons ───────────────────────────────────── */
QPushButton#iconBtn {
    background-color: transparent;
    border: none;
    border-radius: 8px;
    padding: 6px;
    color: #9090A0;
}
QPushButton#iconBtn:hover {
    background-color: #1E1E28;
    color: #E8E8F0;
}

/* ── Labels ─────────────────────────────────────────── */
QLabel#pageTitle {
    font-size: 26px;
    font-weight: 700;
    color: #E8E8F0;
}
QLabel#sectionTitle {
    font-size: 16px;
    font-weight: 600;
    color: #E8E8F0;
}
QLabel#caption {
    font-size: 12px;
    color: #606070;
}
QLabel#accent {
    color: #6C63FF;
    font-weight: 600;
}
QLabel#appName {
    font-size: 18px;
    font-weight: 700;
    color: #6C63FF;
    letter-spacing: 0.5px;
}

/* ── Tab Widget ─────────────────────────────────────── */
QTabWidget::pane {
    border: 1px solid #2A2A3A;
    border-radius: 10px;
    background-color: #1A1A24;
}
QTabBar::tab {
    background-color: transparent;
    color: #9090A0;
    border: none;
    padding: 10px 20px;
    font-size: 13px;
    font-weight: 500;
    border-radius: 8px;
    margin: 2px;
}
QTabBar::tab:selected {
    background-color: rgba(108, 99, 255, 0.2);
    color: #6C63FF;
    font-weight: 600;
}
QTabBar::tab:hover:!selected {
    background-color: #1E1E28;
    color: #E8E8F0;
}

/* ── Slider ─────────────────────────────────────────── */
QSlider::groove:horizontal {
    background: #2A2A3A;
    height: 4px;
    border-radius: 2px;
}
QSlider::handle:horizontal {
    background: #6C63FF;
    width: 16px;
    height: 16px;
    border-radius: 8px;
    margin: -6px 0;
}
QSlider::sub-page:horizontal {
    background: #6C63FF;
    border-radius: 2px;
}

/* ── CheckBox ───────────────────────────────────────── */
QCheckBox {
    color: #E8E8F0;
    font-size: 13px;
    spacing: 8px;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 2px solid #3A3A5A;
    border-radius: 5px;
    background: #13131A;
}
QCheckBox::indicator:checked {
    background: #6C63FF;
    border-color: #6C63FF;
}
QCheckBox::indicator:hover {
    border-color: #6C63FF;
}

/* ── Spin Box ───────────────────────────────────────── */
QSpinBox, QDoubleSpinBox {
    background-color: #13131A;
    border: 1px solid #2A2A3A;
    border-radius: 8px;
    padding: 6px 10px;
    color: #E8E8F0;
    font-size: 13px;
}
QSpinBox:focus, QDoubleSpinBox:focus {
    border-color: #6C63FF;
}

/* ── Table Widget ───────────────────────────────────── */
QTableWidget {
    background-color: #13131A;
    border: 1px solid #2A2A3A;
    border-radius: 10px;
    gridline-color: #1E1E28;
    color: #E8E8F0;
    font-size: 13px;
}
QTableWidget::item:selected {
    background-color: rgba(108, 99, 255, 0.2);
    color: #E8E8F0;
}
QHeaderView::section {
    background-color: #1A1A24;
    color: #9090A0;
    border: none;
    border-bottom: 1px solid #2A2A3A;
    padding: 8px 12px;
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

/* ── Stacked Widget / Pages ─────────────────────────── */
QStackedWidget {
    background-color: #0F0F13;
}

/* ── Group Box ──────────────────────────────────────── */
QGroupBox {
    border: 1px solid #2A2A3A;
    border-radius: 12px;
    margin-top: 16px;
    padding: 16px;
    color: #9090A0;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    top: -8px;
    padding: 0 8px;
    background-color: #0F0F13;
}

/* ── Progress Bar ───────────────────────────────────── */
QProgressBar {
    background-color: #1A1A24;
    border: none;
    border-radius: 4px;
    height: 6px;
    text-align: center;
    color: transparent;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #6C63FF, stop:1 #A855F7);
    border-radius: 4px;
}

/* ── Message Box ────────────────────────────────────── */
QMessageBox {
    background-color: #1A1A24;
    color: #E8E8F0;
}
QMessageBox QPushButton {
    background-color: #6C63FF;
    border: none;
    border-radius: 8px;
    color: white;
    font-weight: 600;
    padding: 8px 20px;
    min-width: 80px;
}
QMessageBox QPushButton:hover {
    background-color: #7D75FF;
}

/* ── Tool Tip ───────────────────────────────────────── */
QToolTip {
    background-color: #1A1A24;
    border: 1px solid #2A2A3A;
    border-radius: 6px;
    color: #E8E8F0;
    padding: 6px 10px;
    font-size: 12px;
}

/* ── Splitter ───────────────────────────────────────── */
QSplitter::handle {
    background-color: #2A2A3A;
    width: 1px;
}

/* ── Status bar ──────────────────────────────────────── */
QStatusBar {
    background-color: #0C0C12;
    color: #606070;
    border-top: 1px solid #1E1E28;
    font-size: 11px;
}
"""


def get_stylesheet() -> str:
    return DARK_STYLESHEET
