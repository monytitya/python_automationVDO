"""
File parsing service.
Supports: PDF, DOCX, TXT, MD, JSON, URL, YouTube transcripts.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Optional

from app.core.exceptions import FileParseError
from config.constants import ContentType, SUPPORTED_EXTENSIONS


class FileService:
    """Extracts plain text from various file types and web sources."""

    # ── File Parsers ──────────────────────────────────────────────────────────

    def parse_file(self, file_path: str) -> tuple[str, ContentType]:
        """Parse any supported file. Returns (text_content, content_type)."""
        path = Path(file_path)
        ext = path.suffix.lstrip(".").lower()
        content_type = SUPPORTED_EXTENSIONS.get(ext, ContentType.TXT)

        if ext == "pdf":
            return self._parse_pdf(file_path), ContentType.PDF
        elif ext in ("docx", "doc"):
            return self._parse_docx(file_path), ContentType.DOCX
        elif ext in ("txt", "md", "json"):
            return self._parse_text(file_path), ContentType.TXT
        else:
            raise FileParseError(file_path, f"Unsupported file type: .{ext}")

    def _parse_pdf(self, file_path: str) -> str:
        try:
            import pdfplumber
            text_parts = []
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        text_parts.append(text)
            return "\n\n".join(text_parts)
        except ImportError:
            raise FileParseError(file_path, "pdfplumber not installed. Run: pip install pdfplumber")
        except Exception as e:
            raise FileParseError(file_path, str(e))

    def _parse_docx(self, file_path: str) -> str:
        try:
            from docx import Document
            doc = Document(file_path)
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            return "\n\n".join(paragraphs)
        except ImportError:
            raise FileParseError(file_path, "python-docx not installed. Run: pip install python-docx")
        except Exception as e:
            raise FileParseError(file_path, str(e))

    def _parse_text(self, file_path: str) -> str:
        try:
            return Path(file_path).read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            raise FileParseError(file_path, str(e))

    # ── Web Sources ───────────────────────────────────────────────────────────

    def fetch_url(self, url: str) -> str:
        """Fetch and extract readable text from a URL."""
        try:
            import requests
            from bs4 import BeautifulSoup
            headers = {"User-Agent": "Mozilla/5.0 (compatible; AIStorySummarizer/1.0)"}
            resp = requests.get(url, headers=headers, timeout=15)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            # Remove script/style elements
            for tag in soup(["script", "style", "nav", "footer", "header"]):
                tag.decompose()
            # Extract main content
            for selector in ["article", "main", ".content", "#content", "body"]:
                el = soup.select_one(selector)
                if el:
                    text = el.get_text(separator="\n", strip=True)
                    if len(text) > 200:
                        return text
            return soup.get_text(separator="\n", strip=True)
        except Exception as e:
            raise FileParseError(url, f"Could not fetch URL: {e}")

    def fetch_youtube_transcript(self, url_or_id: str) -> str:
        """Fetch transcript from a YouTube video."""
        try:
            from youtube_transcript_api import YouTubeTranscriptApi, NoTranscriptFound
            video_id = self._extract_youtube_id(url_or_id)
            if not video_id:
                raise FileParseError(url_or_id, "Could not extract YouTube video ID from URL.")

            # Try to get English transcript first, then any available
            try:
                transcript_list = YouTubeTranscriptApi.get_transcript(video_id, languages=["en"])
            except NoTranscriptFound:
                transcript_list = YouTubeTranscriptApi.get_transcript(video_id)

            text = " ".join(entry["text"] for entry in transcript_list)
            return self._clean_transcript(text)
        except ImportError:
            raise FileParseError(url_or_id, "youtube-transcript-api not installed.")
        except FileParseError:
            raise
        except Exception as e:
            raise FileParseError(url_or_id, f"Could not fetch transcript: {e}")

    def _extract_youtube_id(self, url_or_id: str) -> Optional[str]:
        """Extract video ID from various YouTube URL formats."""
        patterns = [
            r"(?:v=|youtu\.be/|embed/|shorts/)([a-zA-Z0-9_-]{11})",
            r"^([a-zA-Z0-9_-]{11})$",
        ]
        for pattern in patterns:
            m = re.search(pattern, url_or_id)
            if m:
                return m.group(1)
        return None

    def _clean_transcript(self, text: str) -> str:
        """Clean up auto-generated transcript artifacts."""
        # Remove music notes, [Applause], etc.
        text = re.sub(r"\[.*?\]", "", text)
        # Collapse multiple spaces
        text = re.sub(r" +", " ", text)
        # Basic sentence boundary cleanup
        text = re.sub(r"([a-z])\s([A-Z])", r"\1. \2", text)
        return text.strip()

    def is_youtube_url(self, text: str) -> bool:
        return bool(re.search(r"(youtube\.com|youtu\.be)", text))

    def is_url(self, text: str) -> bool:
        return bool(re.match(r"https?://", text.strip()))
