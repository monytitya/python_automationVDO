"""
Main Window — Shell that wires sidebar, top bar, pages, and all controllers.
"""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from PySide6.QtCore import Qt, QThread, Signal, Slot
from PySide6.QtGui import QFont, QCloseEvent
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QStackedWidget, QSizePolicy, QFileDialog, QMessageBox,
    QStatusBar,
)

from app.ui.components.sidebar import Sidebar
from app.ui.components.top_bar import TopBar
from app.ui.components.widgets import ToastNotification
from app.ui.pages.dashboard_page import DashboardPage
from app.ui.pages.summarizer_page import SummarizerPage
from app.ui.pages.chat_page import ChatPage
from app.ui.pages.secondary_pages import HistoryPage, FavoritesPage, LogsPage
from app.ui.pages.settings_page import SettingsPage
from app.ui.theme import get_stylesheet
from config.constants import NavPage, ContentType, SummaryType, Language, EXPORT_FORMATS


class MainWindow(QMainWindow):
    """Root application window — orchestrates all pages and services."""

    def __init__(
        self,
        ai_service,
        file_service,
        tts_service,
        export_service,
        encryption_service,
        logging_service,
        summary_repo,
        history_repo,
        favorite_repo,
        settings_repo,
        log_repo,
    ):
        super().__init__()
        # ── Inject dependencies ───────────────────────────────────────────────
        self._ai      = ai_service
        self._file    = file_service
        self._tts     = tts_service
        self._export  = export_service
        self._enc     = encryption_service
        self._log     = logging_service
        self._sum_repo = summary_repo
        self._hist_repo = history_repo
        self._fav_repo = favorite_repo
        self._set_repo = settings_repo
        self._log_repo = log_repo

        self._current_summary_text = ""
        self._current_summary_title = ""
        self._active_worker: Optional[QThread] = None

        self._setup_window()
        self._setup_ui()
        self._connect_signals()
        self._load_initial_data()

    def _setup_window(self) -> None:
        self.setWindowTitle("AI Story & Movie Summarizer")
        self.setMinimumSize(1100, 700)
        self.resize(1280, 800)
        self.setStyleSheet(get_stylesheet())

    def _setup_ui(self) -> None:
        central = QWidget()
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)

        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Sidebar ───────────────────────────────────────────────────────────
        self._sidebar = Sidebar()
        root.addWidget(self._sidebar)

        # ── Right Side ────────────────────────────────────────────────────────
        right = QWidget()
        right.setStyleSheet("background: #0F0F13;")
        rv = QVBoxLayout(right)
        rv.setContentsMargins(0, 0, 0, 0)
        rv.setSpacing(0)

        # Top Bar
        self._top_bar = TopBar()
        rv.addWidget(self._top_bar)

        # Pages Stack
        self._stack = QStackedWidget()
        self._dash_page     = DashboardPage()
        self._sum_page      = SummarizerPage()
        self._chat_page     = ChatPage()
        self._hist_page     = HistoryPage()
        self._fav_page      = FavoritesPage()
        self._set_page      = SettingsPage()
        self._logs_page     = LogsPage()

        for page in [self._dash_page, self._sum_page, self._chat_page,
                     self._hist_page, self._fav_page, self._set_page, self._logs_page]:
            self._stack.addWidget(page)

        rv.addWidget(self._stack, 1)
        root.addWidget(right, 1)

        # Toast
        self._toast = ToastNotification(central)

        # Status bar
        self.statusBar().showMessage("Ready  ·  AI Story Summarizer v1.0.0")

    def _connect_signals(self) -> None:
        # Sidebar navigation
        self._sidebar.page_changed.connect(self._navigate)
        self._top_bar.settings_clicked.connect(lambda: self._navigate(NavPage.SETTINGS))
        self._top_bar.search_submitted.connect(self._on_search)

        # Dashboard
        self._dash_page.navigate_to_summarizer.connect(lambda: self._navigate(NavPage.SUMMARIZER))
        self._dash_page.open_summary.connect(self._open_summary_by_id)

        # Summarizer
        self._sum_page.summarize_requested.connect(self._on_summarize_requested)
        self._sum_page.save_requested.connect(self._save_summary)
        self._sum_page.export_requested.connect(self._show_export_dialog)
        self._sum_page.tts_requested.connect(self._speak)

        # Chat
        self._chat_page.message_sent.connect(self._on_chat_message)
        self._chat_page.quiz_requested.connect(self._on_quiz_requested)

        # History
        self._hist_page.delete_summary.connect(self._delete_summary)
        self._hist_page.toggle_favorite.connect(self._toggle_favorite)
        self._hist_page.open_summary.connect(self._open_summary_by_id)
        self._hist_page.clear_all.connect(self._clear_history)

        # Favorites
        self._fav_page.open_summary.connect(self._open_summary_by_id)
        self._fav_page.remove_favorite.connect(lambda sid: self._toggle_favorite(sid, False))

        # Settings
        self._set_page.save_requested.connect(self._save_settings)
        self._set_page.api_key_changed.connect(self._update_api_key)

        # Logs
        self._logs_page.clear_logs.connect(self._clear_logs)

    def _load_initial_data(self) -> None:
        """Load DB data into UI on startup."""
        try:
            # Load settings
            settings = self._set_repo.get()
            self._set_page.load_settings(settings)

            # Configure AI service with saved settings
            api_key_enc = settings.openai_api_key_encrypted
            if api_key_enc:
                try:
                    key = self._enc.decrypt(api_key_enc)
                    self._ai.configure(key, settings.openai_model,
                                       settings.openai_temperature, settings.openai_max_tokens)
                    self._log.info("AI service configured from saved settings.", "startup")
                except Exception:
                    pass

            # TTS voices
            if self._tts.is_available():
                self._set_page.set_voices(self._tts.get_voices())

            # Refresh dashboard
            self._refresh_dashboard()

            self._log.success("Application started.", "startup")
        except Exception as e:
            self._log.error(f"Startup error: {e}", "startup", exc=e)

    # ── Navigation ────────────────────────────────────────────────────────────

    def _navigate(self, page: NavPage) -> None:
        idx_map = {
            NavPage.DASHBOARD:  0,
            NavPage.SUMMARIZER: 1,
            NavPage.CHAT:       2,
            NavPage.HISTORY:    3,
            NavPage.FAVORITES:  4,
            NavPage.SETTINGS:   5,
            NavPage.LOGS:       6,
        }
        idx = idx_map.get(page, 0)
        self._stack.setCurrentIndex(idx)
        self._sidebar.navigate_to(page)
        self._top_bar.set_page_title(page.value)

        # Refresh data on page switch
        if page == NavPage.HISTORY:
            self._hist_page.load_summaries(self._sum_repo.get_all())
        elif page == NavPage.FAVORITES:
            self._fav_page.load_favorites(self._sum_repo.get_favorites())
        elif page == NavPage.DASHBOARD:
            self._refresh_dashboard()
        elif page == NavPage.LOGS:
            self._logs_page.load_logs(self._log_repo.get_recent(200))

    # ── Summarizer Flow ───────────────────────────────────────────────────────

    def _on_summarize_requested(self, content: str, content_type_str: str, summary_type_str: str, lang_code: str) -> None:
        """Handle summarize button or file/URL fetch requests."""
        from app.workers.file_worker import FileParseWorker
        from app.workers.ai_worker import AISummaryWorker

        # Detect if this is a fetch-only request (file or URL)
        if content_type_str == "file":
            worker = FileParseWorker(self._file, content, "file", self._ai)
            worker.finished.connect(lambda text, ct: self._sum_page.set_file_content(text))
            worker.error.connect(lambda e: self._toast.show_message(f"File error: {e}", "error"))
            self._run_worker(worker)
            return
        if content_type_str == "url":
            src_type = "youtube" if self._file.is_youtube_url(content) else "url"
            worker = FileParseWorker(self._file, content, src_type, self._ai)
            worker.finished.connect(lambda text, ct: self._sum_page.set_url_content(text))
            worker.error.connect(lambda e: self._toast.show_message(f"Fetch error: {e}", "error"))
            self._run_worker(worker)
            return

        # Actual summarize call
        if not content:
            self._toast.show_message("Please enter a title or content first.", "warning")
            return

        # Map strings to enums
        ct = self._str_to_content_type(content_type_str)
        st = self._str_to_summary_type(summary_type_str)
        lang = self._str_to_language(lang_code)

        self._current_summary_title = content[:80]
        self._sum_page.set_loading(True)
        self._sum_page.set_output("")
        self._log.info(f"Summarizing: {content[:60]!r} [{ct.value}] [{st.value}]", "summarizer")

        worker = AISummaryWorker(self._ai, content, ct, st, lang)
        worker.token_received.connect(self._sum_page.append_token)
        worker.finished.connect(self._on_summary_done)
        worker.error.connect(self._on_ai_error)
        self._run_worker(worker)

    def _on_summary_done(self, full_text: str) -> None:
        self._current_summary_text = full_text
        self._sum_page.set_loading(False)
        self._sum_page.set_token_info(
            self._ai._model,
            len(full_text.split()) * 4 // 3,
        )
        # Update chat context
        self._chat_page.set_story_context(full_text, self._current_summary_title)
        self._log.success(f"Summary done: {len(full_text)} chars", "summarizer")
        self._toast.show_message("Summary generated!", "success")
        self.statusBar().showMessage(f"Summary complete  ·  {len(full_text.split())} words")

    def _on_ai_error(self, error: str) -> None:
        self._sum_page.set_loading(False)
        self._log.error(error, "ai_service")
        self._toast.show_message(error, "error")
        if "API key" in error:
            self._navigate(NavPage.SETTINGS)

    # ── Chat Flow ─────────────────────────────────────────────────────────────

    def _on_chat_message(self, messages: list, story_context: str) -> None:
        from app.workers.ai_worker import AIChatWorker
        worker = AIChatWorker(self._ai, messages, story_context or self._current_summary_text)
        worker.token_received.connect(self._chat_page.append_token)
        worker.finished.connect(self._chat_page.finish_response)
        worker.error.connect(self._chat_page.show_error)
        self._run_worker(worker)

    def _on_quiz_requested(self, context: str) -> None:
        from app.workers.ai_worker import AIQuizWorker
        from config.constants import Language
        ctx = context or self._current_summary_text
        if not ctx:
            self._toast.show_message("Load a story first before generating a quiz.", "warning")
            return
        worker = AIQuizWorker(self._ai, ctx, Language.ENGLISH)
        worker.token_received.connect(self._chat_page.append_token)
        worker.finished.connect(self._chat_page.finish_response)
        worker.error.connect(self._chat_page.show_error)
        self._run_worker(worker)

    # ── Save / Favorite / Delete ──────────────────────────────────────────────

    def _save_summary(self, title: str, ct_str: str, st_str: str, lang_str: str, output: str) -> None:
        from app.database.models.summary_model import SummaryORM
        from app.database.models.history_model import HistoryORM
        try:
            s = SummaryORM(
                title=title or "Untitled",
                content_type=ct_str,
                summary_type=st_str,
                language=lang_str[:2],
                input_text=title,
                output_text=output,
                model_used=self._ai._model,
                tokens_used=len(output.split()) * 4 // 3,
            )
            saved = self._sum_repo.add(s)
            h = HistoryORM(
                title=saved.title,
                content_type=saved.content_type,
                summary_type=saved.summary_type,
                language=saved.language,
                preview=output[:500],
                summary_id=saved.id,
            )
            self._hist_repo.add(h)
            self._log.success(f"Saved summary: {title}", "storage")
            self._toast.show_message("Summary saved!", "success")
            self._refresh_dashboard()
        except Exception as e:
            self._log.error(str(e), "storage", exc=e)
            self._toast.show_message(f"Save failed: {e}", "error")

    def _toggle_favorite(self, summary_id: int, is_fav: bool) -> None:
        try:
            s = self._sum_repo.get_by_id(summary_id)
            if s:
                s.is_favorite = is_fav
                self._sum_repo.update(s)
                action = "Added to" if is_fav else "Removed from"
                self._toast.show_message(f"{action} favorites!", "success")
                self._refresh_dashboard()
        except Exception as e:
            self._log.error(str(e), "storage", exc=e)

    def _delete_summary(self, summary_id: int) -> None:
        self._sum_repo.delete(summary_id)
        self._hist_page.load_summaries(self._sum_repo.get_all())
        self._refresh_dashboard()
        self._toast.show_message("Summary deleted.", "info")

    def _open_summary_by_id(self, summary_id: int) -> None:
        s = self._sum_repo.get_by_id(summary_id)
        if s:
            self._sum_page.set_output(s.output_text)
            self._current_summary_text = s.output_text
            self._current_summary_title = s.title
            self._chat_page.set_story_context(s.output_text, s.title)
            self._navigate(NavPage.SUMMARIZER)

    # ── Export / TTS ──────────────────────────────────────────────────────────

    def _show_export_dialog(self, content: str, title: str) -> None:
        if not content:
            self._toast.show_message("Nothing to export yet.", "warning")
            return
        fmt_str = ", ".join(["PDF (*.pdf)", "Word (*.docx)", "Text (*.txt)", "Markdown (*.md)", "JSON (*.json)"])
        path, selected_filter = QFileDialog.getSaveFileName(
            self, "Export Summary", title or "summary",
            "PDF (*.pdf);;Word (*.docx);;Text (*.txt);;Markdown (*.md);;JSON (*.json)"
        )
        if not path:
            return
        fmt = selected_filter.split("(")[0].strip()
        try:
            meta = {"Content Type": self._sum_page._content_type_combo.currentText(),
                    "Summary Type": self._sum_page._summary_type_combo.currentText(),
                    "Generated": datetime.now().strftime("%Y-%m-%d %H:%M")}
            self._export.export(path, content, title, fmt, meta)
            self._log.success(f"Exported to {path}", "export")
            self._toast.show_message(f"Exported as {fmt}!", "success")
        except Exception as e:
            self._log.error(str(e), "export", exc=e)
            self._toast.show_message(f"Export failed: {e}", "error")

    def _speak(self, text: str) -> None:
        if not text:
            return
        if self._tts.is_speaking:
            self._tts.stop()
        else:
            self._tts.speak(text[:2000])

    # ── Settings ──────────────────────────────────────────────────────────────

    def _save_settings(self, data: dict) -> None:
        try:
            s = self._set_repo.get()
            s.openai_model       = data.get("openai_model", s.openai_model)
            s.openai_temperature = data.get("openai_temperature", s.openai_temperature)
            s.openai_max_tokens  = data.get("openai_max_tokens", s.openai_max_tokens)
            s.openai_streaming   = data.get("openai_streaming", s.openai_streaming)
            s.language           = data.get("language", s.language)
            s.tts_rate           = data.get("tts_rate", s.tts_rate)
            s.tts_volume         = data.get("tts_volume", s.tts_volume)
            self._set_repo.save(s)

            # Re-configure AI
            self._ai._model = s.openai_model
            self._ai._temperature = s.openai_temperature
            self._ai._max_tokens = s.openai_max_tokens

            # Re-configure TTS
            self._tts.set_rate(s.tts_rate)
            self._tts.set_volume(s.tts_volume)

            self._log.success("Settings saved.", "settings")
            self._toast.show_message("Settings saved!", "success")
        except Exception as e:
            self._log.error(str(e), "settings", exc=e)
            self._toast.show_message(f"Save failed: {e}", "error")

    def _update_api_key(self, api_key: str) -> None:
        try:
            encrypted = self._enc.encrypt(api_key)
            self._set_repo.update_api_key(encrypted)
            self._ai.configure(
                api_key,
                self._ai._model,
                self._ai._temperature,
                self._ai._max_tokens,
            )
            self._log.success("API key updated.", "settings")
            self._toast.show_message("API key saved & activated!", "success")
        except Exception as e:
            self._log.error(str(e), "settings", exc=e)
            self._toast.show_message(f"API key error: {e}", "error")

    # ── Search ────────────────────────────────────────────────────────────────

    def _on_search(self, query: str) -> None:
        if not query:
            return
        results = self._sum_repo.search(query)
        self._hist_page.load_summaries(results)
        self._navigate(NavPage.HISTORY)

    # ── History / Logs ────────────────────────────────────────────────────────

    def _clear_history(self) -> None:
        reply = QMessageBox.question(self, "Clear History", "Delete all history? This cannot be undone.",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self._hist_repo.clear_all()
            self._hist_page.load_summaries([])
            self._refresh_dashboard()
            self._toast.show_message("History cleared.", "info")

    def _clear_logs(self) -> None:
        self._log_repo.clear_all()
        self._logs_page.load_logs([])
        self._toast.show_message("Logs cleared.", "info")

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _refresh_dashboard(self) -> None:
        total = self._sum_repo.count()
        favs  = len(self._sum_repo.get_favorites())
        today = sum(
            1 for s in self._sum_repo.get_all()
            if s.created_at and s.created_at.date() == datetime.utcnow().date()
        )
        langs = len({s.language for s in self._sum_repo.get_all()})
        self._dash_page.update_stats(total, favs, today, langs)
        self._dash_page.load_recent_summaries(self._sum_repo.get_recent(8))

    def _run_worker(self, worker: QThread) -> None:
        if self._active_worker and self._active_worker.isRunning():
            self._active_worker.terminate()
        self._active_worker = worker
        worker.start()

    @staticmethod
    def _str_to_content_type(s: str) -> ContentType:
        for ct in ContentType:
            if ct.value == s:
                return ct
        return ContentType.MOVIE

    @staticmethod
    def _str_to_summary_type(s: str) -> SummaryType:
        for st in SummaryType:
            if st.value == s:
                return st
        return SummaryType.SHORT

    @staticmethod
    def _str_to_language(code: str) -> Language:
        for lang in Language:
            if lang.value == code:
                return lang
        return Language.ENGLISH

    def closeEvent(self, event: QCloseEvent) -> None:
        if self._active_worker and self._active_worker.isRunning():
            self._active_worker.terminate()
            self._active_worker.wait(1000)
        if self._tts.is_speaking:
            self._tts.stop()
        self._log.info("Application closed.", "app")
        event.accept()
