"""
AI Story & Movie Summarizer
Entry point — DI container, app bootstrap, and exception handler.
"""
from __future__ import annotations

import sys
import traceback
from pathlib import Path

# ── Ensure project root is on PYTHONPATH ─────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from config.settings import settings


def build_app() -> tuple:
    """
    Dependency Injection container.
    Builds and wires all services and repositories.
    Returns (main_window, splash_screen).
    """
    from app.ui.splash_screen import SplashScreen
    splash = SplashScreen()
    splash.show()
    QApplication.processEvents()

    # ── 1. Database ───────────────────────────────────────────────────────────
    splash.set_progress(10, "Initializing database")
    from app.database.base import init_db, get_session
    init_db()
    session = get_session()

    # ── 2. Repositories ───────────────────────────────────────────────────────
    splash.set_progress(25, "Loading repositories")
    from app.database.repositories.summary_repository import SummaryRepository
    from app.database.repositories.history_repository import HistoryRepository
    from app.database.repositories.favorite_repository import FavoriteRepository
    from app.database.repositories.settings_repository import SettingsRepository
    from app.database.repositories.log_repository import LogRepository
    from app.database.repositories.document_repository import DocumentRepository

    sum_repo  = SummaryRepository(session)
    hist_repo = HistoryRepository(session)
    fav_repo  = FavoriteRepository(session)
    set_repo  = SettingsRepository(session)
    log_repo  = LogRepository(session)
    doc_repo  = DocumentRepository(session)

    # ── 3. Services ───────────────────────────────────────────────────────────
    splash.set_progress(45, "Starting services")
    from app.services.logging_service import LoggingService
    from app.services.encryption_service import EncryptionService
    from app.services.ai_service import AIService
    from app.services.file_service import FileService
    from app.services.tts_service import TTSService
    from app.services.export_service import ExportService

    log_svc  = LoggingService(log_repo)
    enc_svc  = EncryptionService()
    ai_svc   = AIService(
        model=settings.openai_model,
        temperature=settings.openai_temperature,
        max_tokens=settings.openai_max_tokens,
    )
    file_svc   = FileService()
    tts_svc    = TTSService()
    export_svc = ExportService()

    # ── 4. Main Window ────────────────────────────────────────────────────────
    splash.set_progress(75, "Building UI")
    from app.ui.main_window import MainWindow
    window = MainWindow(
        ai_service=ai_svc,
        file_service=file_svc,
        tts_service=tts_svc,
        export_service=export_svc,
        encryption_service=enc_svc,
        logging_service=log_svc,
        summary_repo=sum_repo,
        history_repo=hist_repo,
        favorite_repo=fav_repo,
        settings_repo=set_repo,
        log_repo=log_repo,
    )

    splash.set_progress(100, "Ready!")
    return window, splash


def global_exception_handler(exc_type, exc_value, exc_tb) -> None:
    """Show a dialog for unhandled exceptions instead of crashing silently."""
    error_msg = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
    print(error_msg, file=sys.stderr)
    try:
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Critical)
        msg.setWindowTitle("Unexpected Error")
        msg.setText(f"<b>{exc_type.__name__}</b>: {exc_value}")
        msg.setDetailedText(error_msg)
        msg.setStyleSheet("""
            QMessageBox { background: #1A1A24; color: #E8E8F0; }
            QPushButton { background: #6C63FF; border: none; border-radius: 8px;
                          color: white; font-weight: 600; padding: 8px 20px; }
            QPushButton:hover { background: #7D75FF; }
        """)
        msg.exec()
    except Exception:
        pass


def main() -> None:
    # ── Qt App ────────────────────────────────────────────────────────────────
    app = QApplication(sys.argv)
    app.setApplicationName("AI Story & Movie Summarizer")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("AI Story Summarizer")

    # Enable high-DPI
    app.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)

    # Global font
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    # Global exception handler
    sys.excepthook = global_exception_handler

    try:
        window, splash = build_app()
    except Exception as e:
        tb = traceback.format_exc()
        print(tb)
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Critical)
        msg.setWindowTitle("Startup Error")
        msg.setText(f"Failed to start the application:\n\n{e}")
        msg.setDetailedText(tb)
        msg.exec()
        sys.exit(1)

    window.show()
    splash.finish(window)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
