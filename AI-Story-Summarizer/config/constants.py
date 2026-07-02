"""Application-wide enumerations and constants."""
from __future__ import annotations

from enum import Enum, auto


class ContentType(str, Enum):
    MOVIE = "Movie"
    TV_SERIES = "TV Series"
    ANIME = "Anime"
    NOVEL = "Novel"
    STORY = "Story"
    DRAMA = "Drama"
    YOUTUBE = "YouTube"
    VIDEO = "Video File"
    PDF = "PDF"
    DOCX = "Word Document"
    TXT = "Text File"
    URL = "URL"
    TEXT = "Pasted Text"


class SummaryType(str, Enum):
    SHORT = "Short Summary"
    DETAILED = "Detailed Summary"
    CHAPTER = "Chapter Summary"
    EPISODE = "Episode Summary"
    ENDING = "Ending Explanation"
    CHARACTERS = "Character Explanation"
    RELATIONSHIPS = "Relationship Analysis"
    TIMELINE = "Timeline"
    EVENTS = "Important Events"
    THEMES = "Themes"
    LESSONS = "Lessons"
    QUOTES = "Key Quotes"
    GENRE = "Genre Analysis"
    MOOD = "Mood Analysis"


class Language(str, Enum):
    ENGLISH = "en"
    KHMER = "km"
    THAI = "th"
    VIETNAMESE = "vi"
    CHINESE = "zh"
    JAPANESE = "ja"
    KOREAN = "ko"


LANGUAGE_LABELS = {
    Language.ENGLISH: "English",
    Language.KHMER: "ភាសាខ្មែរ (Khmer)",
    Language.THAI: "ภาษาไทย (Thai)",
    Language.VIETNAMESE: "Tiếng Việt (Vietnamese)",
    Language.CHINESE: "中文 (Chinese)",
    Language.JAPANESE: "日本語 (Japanese)",
    Language.KOREAN: "한국어 (Korean)",
}


class LogLevel(str, Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    SUCCESS = "SUCCESS"
    DEBUG = "DEBUG"


class NavPage(str, Enum):
    DASHBOARD = "Dashboard"
    SUMMARIZER = "Summarizer"
    CHAT = "AI Chat"
    HISTORY = "History"
    FAVORITES = "Favorites"
    SETTINGS = "Settings"
    LOGS = "Logs"


# ── AI Models available ───────────────────────────────────────────────────────
AI_MODELS = [
    "gpt-4.1",
    "gpt-4.1-mini",
    "gpt-4o",
    "gpt-4o-mini",
    "gpt-4-turbo",
    "gpt-3.5-turbo",
]

# ── Sidebar nav items: (label, icon_name, page_enum) ─────────────────────────
SIDEBAR_ITEMS = [
    ("Dashboard",  "dashboard",   NavPage.DASHBOARD),
    ("Summarizer", "auto_stories", NavPage.SUMMARIZER),
    ("AI Chat",    "chat",        NavPage.CHAT),
    ("History",    "history",     NavPage.HISTORY),
    ("Favorites",  "favorite",    NavPage.FAVORITES),
    ("Settings",   "settings",    NavPage.SETTINGS),
    ("Logs",       "article",     NavPage.LOGS),
]

# ── Accepted file extensions ──────────────────────────────────────────────────
SUPPORTED_EXTENSIONS = {
    # Documents
    "pdf":  ContentType.PDF,
    "docx": ContentType.DOCX,
    "doc":  ContentType.DOCX,
    "txt":  ContentType.TXT,
    "md":   ContentType.TXT,
    "json": ContentType.TXT,
    # Video
    "mp4":  ContentType.VIDEO,
    "mkv":  ContentType.VIDEO,
    "avi":  ContentType.VIDEO,
    "mov":  ContentType.VIDEO,
    "webm": ContentType.VIDEO,
    "flv":  ContentType.VIDEO,
    "wmv":  ContentType.VIDEO,
    "m4v":  ContentType.VIDEO,
    "3gp":  ContentType.VIDEO,
}

# ── Export formats ────────────────────────────────────────────────────────────
EXPORT_FORMATS = ["PDF", "Word (.docx)", "Text (.txt)", "Markdown (.md)", "JSON"]

APP_TITLE = "AI Story & Movie Summarizer"
APP_VERSION = "1.0.0"
