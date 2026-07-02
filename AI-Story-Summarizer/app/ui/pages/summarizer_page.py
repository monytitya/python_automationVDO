"""
Summarizer Page — Main AI summarization interface.
"""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QTextEdit, QLineEdit,
    QFileDialog, QFrame, QProgressBar, QSplitter,
    QScrollArea, QTabWidget, QSizePolicy,
)

from config.constants import ContentType, SummaryType, Language, LANGUAGE_LABELS, AI_MODELS


class SummarizerPage(QWidget):
    """Main summarizer interface."""

    # Signals emitted to MainWindow/Controller
    summarize_requested = Signal(str, str, str, str)   # content, content_type, summary_type, language
    export_requested = Signal(str, str)                # content, title
    tts_requested = Signal(str)
    save_requested = Signal(str, str, str, str, str)   # title, content_type, summary_type, language, output

    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_output = ""
        self._setup_ui()

    def _setup_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 24, 32, 24)
        root.setSpacing(20)

        # ── Title ─────────────────────────────────────────────────────────────
        title_row = QHBoxLayout()
        title = QLabel("✨ Summarizer")
        title.setStyleSheet("font-size: 24px; font-weight: 700; color: #E8E8F0; background: transparent;")
        sub = QLabel("Summarize any movie, story, book, or document with AI")
        sub.setStyleSheet("font-size: 13px; color: #9090A0; background: transparent;")
        col = QVBoxLayout()
        col.setSpacing(2)
        col.addWidget(title)
        col.addWidget(sub)
        title_row.addLayout(col)
        title_row.addStretch()
        root.addLayout(title_row)

        # ── Splitter: Input | Output ──────────────────────────────────────────
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setChildrenCollapsible(False)
        splitter.setHandleWidth(1)
        splitter.setStyleSheet("QSplitter::handle { background: #2A2A3A; }")

        # ── LEFT PANEL ────────────────────────────────────────────────────────
        left = QWidget()
        left.setMinimumWidth(360)
        lv = QVBoxLayout(left)
        lv.setContentsMargins(0, 0, 12, 0)
        lv.setSpacing(14)

        # Input Tabs
        self._input_tabs = QTabWidget()
        self._input_tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #2A2A3A; border-radius: 12px; background: #1A1A24; }
            QTabBar::tab { padding: 8px 16px; color: #9090A0; border: none; border-radius: 6px; font-size: 12px; }
            QTabBar::tab:selected { background: rgba(108,99,255,0.2); color: #6C63FF; font-weight: 600; }
            QTabBar::tab:hover:!selected { background: #1E1E28; color: #E8E8F0; }
        """)

        # Tab 1: Title Search
        tab_title = QWidget()
        tv = QVBoxLayout(tab_title)
        tv.setContentsMargins(16, 16, 16, 16)
        tv.setSpacing(10)
        tv.addWidget(self._make_label("Movie / Story Title"))
        self._title_input = QLineEdit()
        self._title_input.setPlaceholderText("e.g. Inception, Attack on Titan, Harry Potter...")
        self._title_input.setMinimumHeight(42)
        tv.addWidget(self._title_input)
        tv.addStretch()
        self._input_tabs.addTab(tab_title, "🔍 Title")

        # Tab 2: Paste Text
        tab_text = QWidget()
        txv = QVBoxLayout(tab_text)
        txv.setContentsMargins(16, 16, 16, 16)
        txv.setSpacing(10)
        txv.addWidget(self._make_label("Paste your text"))
        self._paste_input = QTextEdit()
        self._paste_input.setPlaceholderText("Paste a story, synopsis, article, or any text here...")
        self._paste_input.setMinimumHeight(140)
        txv.addWidget(self._paste_input, 1)
        self._input_tabs.addTab(tab_text, "📝 Text")

        # Tab 3: File Upload
        tab_file = QWidget()
        fv = QVBoxLayout(tab_file)
        fv.setContentsMargins(16, 16, 16, 16)
        fv.setSpacing(10)
        fv.addWidget(self._make_label("Import File (PDF / DOCX / TXT)"))
        self._file_path_lbl = QLabel("No file selected")
        self._file_path_lbl.setStyleSheet("color: #606070; font-size: 12px; background: transparent;")
        self._file_path_lbl.setWordWrap(True)
        browse_btn = QPushButton("📂  Browse File")
        browse_btn.setObjectName("secondaryBtn")
        browse_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        browse_btn.clicked.connect(self._browse_file)
        self._file_preview = QTextEdit()
        self._file_preview.setPlaceholderText("File content preview...")
        self._file_preview.setReadOnly(True)
        self._file_preview.setMinimumHeight(100)
        fv.addWidget(browse_btn)
        fv.addWidget(self._file_path_lbl)
        fv.addWidget(self._file_preview, 1)
        self._input_tabs.addTab(tab_file, "📁 File")

        # Tab 4: YouTube / URL
        tab_url = QWidget()
        uv = QVBoxLayout(tab_url)
        uv.setContentsMargins(16, 16, 16, 16)
        uv.setSpacing(10)
        uv.addWidget(self._make_label("YouTube URL or Website URL"))
        self._url_input = QLineEdit()
        self._url_input.setPlaceholderText("https://youtube.com/watch?v=... or any article URL")
        self._url_input.setMinimumHeight(42)
        fetch_btn = QPushButton("🌐  Fetch Content")
        fetch_btn.setObjectName("secondaryBtn")
        fetch_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        fetch_btn.clicked.connect(self._fetch_url)
        self._url_preview = QTextEdit()
        self._url_preview.setPlaceholderText("Fetched content will appear here...")
        self._url_preview.setReadOnly(True)
        self._url_preview.setMinimumHeight(80)
        uv.addWidget(self._url_input)
        uv.addWidget(fetch_btn)
        uv.addWidget(self._url_preview, 1)
        self._input_tabs.addTab(tab_url, "🌐 URL/YT")

        lv.addWidget(self._input_tabs, 1)

        # ── Settings Section ──────────────────────────────────────────────────
        settings_frame = QFrame()
        settings_frame.setObjectName("card")
        settings_frame.setStyleSheet("""
            QFrame#card { background: #1A1A24; border: 1px solid #2A2A3A; border-radius: 12px; }
        """)
        sv = QVBoxLayout(settings_frame)
        sv.setContentsMargins(16, 14, 16, 14)
        sv.setSpacing(12)

        sv.addWidget(self._make_label("Content Type"))
        self._content_type_combo = self._make_combo([ct.value for ct in ContentType])
        sv.addWidget(self._content_type_combo)

        sv.addWidget(self._make_label("Summary Type"))
        self._summary_type_combo = self._make_combo([st.value for st in SummaryType])
        sv.addWidget(self._summary_type_combo)

        sv.addWidget(self._make_label("Output Language"))
        self._language_combo = self._make_combo(list(LANGUAGE_LABELS.values()))
        sv.addWidget(self._language_combo)

        lv.addWidget(settings_frame)

        # ── Summarize Button ──────────────────────────────────────────────────
        self._summarize_btn = QPushButton("  ✨  Generate Summary")
        self._summarize_btn.setObjectName("primaryBtn")
        self._summarize_btn.setMinimumHeight(48)
        self._summarize_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._summarize_btn.clicked.connect(self._on_summarize)
        lv.addWidget(self._summarize_btn)

        # ── Progress ──────────────────────────────────────────────────────────
        self._progress = QProgressBar()
        self._progress.setRange(0, 0)  # Indeterminate
        self._progress.setFixedHeight(4)
        self._progress.hide()
        lv.addWidget(self._progress)

        splitter.addWidget(left)

        # ── RIGHT PANEL (Output) ──────────────────────────────────────────────
        right = QWidget()
        right.setMinimumWidth(400)
        rv = QVBoxLayout(right)
        rv.setContentsMargins(12, 0, 0, 0)
        rv.setSpacing(12)

        # Output header
        out_header = QHBoxLayout()
        out_lbl = QLabel("AI Output")
        out_lbl.setStyleSheet("font-size: 15px; font-weight: 600; color: #E8E8F0; background: transparent;")

        self._copy_btn   = self._make_action_btn("📋 Copy")
        self._tts_btn    = self._make_action_btn("🔊 Listen")
        self._save_btn   = self._make_action_btn("💾 Save")
        self._export_btn = self._make_action_btn("📤 Export")

        self._copy_btn.clicked.connect(self._copy_output)
        self._tts_btn.clicked.connect(lambda: self.tts_requested.emit(self._current_output))
        self._save_btn.clicked.connect(self._save_summary)
        self._export_btn.clicked.connect(lambda: self.export_requested.emit(self._current_output, self._get_title()))

        out_header.addWidget(out_lbl)
        out_header.addStretch()
        for btn in [self._copy_btn, self._tts_btn, self._save_btn, self._export_btn]:
            out_header.addWidget(btn)
        rv.addLayout(out_header)

        # Output text area
        self._output_area = QTextEdit()
        self._output_area.setReadOnly(True)
        self._output_area.setPlaceholderText(
            "Your AI-generated summary will appear here...\n\n"
            "💡 Tip: Enter a movie title, paste text, upload a file, or provide a URL on the left."
        )
        self._output_area.setStyleSheet("""
            QTextEdit {
                background: #13131A;
                border: 1px solid #2A2A3A;
                border-radius: 12px;
                padding: 16px;
                color: #E8E8F0;
                font-size: 14px;
                line-height: 1.6;
            }
        """)
        rv.addWidget(self._output_area, 1)

        # Token info
        self._token_lbl = QLabel("")
        self._token_lbl.setStyleSheet("font-size: 11px; color: #606070; background: transparent;")
        rv.addWidget(self._token_lbl)

        splitter.addWidget(right)
        splitter.setSizes([420, 580])
        root.addWidget(splitter, 1)

    # ── Helper builders ───────────────────────────────────────────────────────

    def _make_label(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setStyleSheet("font-size: 12px; font-weight: 600; color: #9090A0; letter-spacing: 0.5px; background: transparent;")
        return lbl

    def _make_combo(self, items: list) -> QComboBox:
        cb = QComboBox()
        cb.addItems(items)
        return cb

    def _make_action_btn(self, text: str) -> QPushButton:
        btn = QPushButton(text)
        btn.setObjectName("secondaryBtn")
        btn.setFixedHeight(32)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        return btn

    # ── Event Handlers ────────────────────────────────────────────────────────

    def _browse_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Open File", "",
            "All Supported (*.pdf *.docx *.doc *.txt *.md *.json *.mp4 *.mkv *.avi *.mov *.webm *.flv *.wmv *.m4v *.3gp);;"
            "Video Files (*.mp4 *.mkv *.avi *.mov *.webm *.flv *.wmv *.m4v *.3gp);;"
            "PDF (*.pdf);;Word (*.docx *.doc);;Text (*.txt *.md *.json)"
        )
        if path:
            self._file_path_lbl.setText(path)
            self._file_path_lbl.setStyleSheet("color: #6C63FF; font-size: 12px; background: transparent;")
            # Signal to controller
            self.summarize_requested.emit(path, "file", "", "")

    def _fetch_url(self) -> None:
        url = self._url_input.text().strip()
        if url:
            self.summarize_requested.emit(url, "url", "", "")

    def _on_summarize(self) -> None:
        content = self._get_input_content()
        if not content:
            return
        ct = self._content_type_combo.currentText()
        st = self._summary_type_combo.currentText()
        lang_label = self._language_combo.currentText()
        # Map display label back to language code
        from config.constants import Language, LANGUAGE_LABELS
        lang_code = "en"
        for code, label in LANGUAGE_LABELS.items():
            if label == lang_label:
                lang_code = code.value
                break
        self.summarize_requested.emit(content, ct, st, lang_code)

    def _get_input_content(self) -> str:
        idx = self._input_tabs.currentIndex()
        if idx == 0:
            return self._title_input.text().strip()
        elif idx == 1:
            return self._paste_input.toPlainText().strip()
        elif idx == 2:
            return self._file_preview.toPlainText().strip()
        elif idx == 3:
            return self._url_preview.toPlainText().strip()
        return ""

    def _get_title(self) -> str:
        idx = self._input_tabs.currentIndex()
        if idx == 0:
            return self._title_input.text().strip() or "Summary"
        t = self._get_input_content()
        return (t[:60] + "...") if len(t) > 60 else (t or "Summary")

    def _copy_output(self) -> None:
        from PySide6.QtWidgets import QApplication
        QApplication.clipboard().setText(self._current_output)

    def _save_summary(self) -> None:
        if self._current_output:
            self.save_requested.emit(
                self._get_title(),
                self._content_type_combo.currentText(),
                self._summary_type_combo.currentText(),
                self._language_combo.currentText(),
                self._current_output,
            )

    # ── Public API (called by controller) ─────────────────────────────────────

    def set_file_content(self, content: str) -> None:
        self._file_preview.setPlainText(content)

    def set_url_content(self, content: str) -> None:
        self._url_preview.setPlainText(content)

    def set_loading(self, loading: bool) -> None:
        self._summarize_btn.setEnabled(not loading)
        self._summarize_btn.setText("  ⏳  Generating..." if loading else "  ✨  Generate Summary")
        if loading:
            self._progress.show()
            self._output_area.clear()
        else:
            self._progress.hide()

    def append_token(self, token: str) -> None:
        """Called per streaming token — appends to output area."""
        self._current_output += token
        self._output_area.setPlainText(self._current_output)
        # Auto-scroll to bottom
        sb = self._output_area.verticalScrollBar()
        sb.setValue(sb.maximum())

    def set_output(self, text: str) -> None:
        self._current_output = text
        self._output_area.setPlainText(text)

    def set_token_info(self, model: str, approx_tokens: int) -> None:
        self._token_lbl.setText(f"Model: {model}  ·  ~{approx_tokens:,} tokens")

    def clear(self) -> None:
        self._current_output = ""
        self._output_area.clear()
        self._token_lbl.clear()
