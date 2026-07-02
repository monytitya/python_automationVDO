"""
AI Service: OpenAI GPT integration with streaming support.
Implements all 14 summary types across 7 languages.
"""
from __future__ import annotations

import json
from typing import AsyncIterator, Generator, Optional

from openai import OpenAI, APIError, AuthenticationError, RateLimitError

from app.core.exceptions import AIServiceError, APIKeyMissingError
from config.constants import ContentType, Language, SummaryType, LANGUAGE_LABELS


# ── Prompt Templates ─────────────────────────────────────────────────────────

LANGUAGE_INSTRUCTION = {
    Language.ENGLISH:    "Respond in English.",
    Language.KHMER:      "Respond in Khmer (ភាសាខ្មែរ).",
    Language.THAI:       "Respond in Thai (ภาษาไทย).",
    Language.VIETNAMESE: "Respond in Vietnamese (Tiếng Việt).",
    Language.CHINESE:    "Respond in Simplified Chinese (中文).",
    Language.JAPANESE:   "Respond in Japanese (日本語).",
    Language.KOREAN:     "Respond in Korean (한국어).",
}

SUMMARY_PROMPTS = {
    SummaryType.SHORT: (
        "Write a concise short summary (2–4 paragraphs) of the following {type}. "
        "Cover the plot, main characters, and key message. Be engaging and clear."
    ),
    SummaryType.DETAILED: (
        "Write a comprehensive, detailed summary of the following {type}. "
        "Cover the full plot from beginning to end, all major characters, subplots, "
        "turning points, and the resolution. Be thorough and well-structured."
    ),
    SummaryType.CHAPTER: (
        "Provide a chapter-by-chapter (or part-by-part) summary of the following {type}. "
        "For each chapter/part: give its title/number, the key events, and characters involved."
    ),
    SummaryType.EPISODE: (
        "Provide an episode-by-episode summary of the following {type}. "
        "For each episode: give the episode number, title if known, key events, and cliffhangers."
    ),
    SummaryType.ENDING: (
        "Explain the ending of the following {type} in detail. "
        "What happens to each main character? What is the resolution? "
        "Explain any twists, ambiguous moments, or post-credits scenes."
    ),
    SummaryType.CHARACTERS: (
        "Provide a detailed character analysis of the following {type}. "
        "For each significant character: their name, role, personality, motivations, "
        "arc/growth, and their fate at the end. Format as clear sections."
    ),
    SummaryType.RELATIONSHIPS: (
        "Analyze the character relationships in the following {type}. "
        "Describe the key relationships: romantic, familial, rivalries, friendships, "
        "and how they evolve throughout the story. Include a relationship map description."
    ),
    SummaryType.TIMELINE: (
        "Create a chronological timeline of events in the following {type}. "
        "List events in order with timestamps/chapters where applicable. "
        "Include flashbacks in their proper chronological position."
    ),
    SummaryType.EVENTS: (
        "List and explain the most important events/moments in the following {type}. "
        "For each event: what happened, why it matters, and how it changed the story. "
        "Rank them by importance."
    ),
    SummaryType.THEMES: (
        "Analyze the major themes in the following {type}. "
        "For each theme: name it, explain how it manifests in the story with specific examples, "
        "and discuss its significance and message to the audience."
    ),
    SummaryType.LESSONS: (
        "What are the key life lessons, moral messages, and takeaways from the following {type}? "
        "For each lesson: state it clearly and explain which characters or events illustrate it."
    ),
    SummaryType.QUOTES: (
        "Extract and explain the most memorable, meaningful, or iconic quotes from the following {type}. "
        "For each quote: provide the exact quote, who said it, the context, and why it is significant."
    ),
    SummaryType.GENRE: (
        "Perform a detailed genre analysis of the following {type}. "
        "Identify the primary and sub-genres, genre conventions used, how it subverts or embraces "
        "tropes, and compare it to similar works in the same genre."
    ),
    SummaryType.MOOD: (
        "Analyze the mood, tone, and atmosphere of the following {type}. "
        "How does it make the audience feel? How is this mood created through "
        "narrative techniques, pacing, setting, and character dynamics? "
        "Does the mood shift throughout the story?"
    ),
}

SYSTEM_PROMPT = """You are an expert literary analyst, film critic, and storytelling expert 
with deep knowledge of movies, TV series, anime, novels, dramas, and stories from all cultures worldwide.
You provide insightful, engaging, and accurate analyses.
Format your responses with clear headings using markdown (## for sections, **bold** for emphasis).
Always be thorough yet readable. Never include spoiler warnings — users explicitly want this content."""

CHAT_SYSTEM_PROMPT = """You are an AI assistant that is an expert on the story/movie/show provided.
Answer questions accurately based on the content. If something is unclear, say so.
Be conversational, engaging, and helpful. Use markdown for formatting when appropriate.
You can also generate quizzes, recommend similar content, and explain complex plot points."""


class AIService:
    """OpenAI GPT service for summaries and chat."""

    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4.1",
                 temperature: float = 0.7, max_tokens: int = 4096):
        self._api_key = api_key
        self._model = model
        self._temperature = temperature
        self._max_tokens = max_tokens
        self._client: Optional[OpenAI] = None

    def configure(self, api_key: str, model: str = "gpt-4.1",
                  temperature: float = 0.7, max_tokens: int = 4096) -> None:
        """(Re-)configure the service with a new API key and settings."""
        self._api_key = api_key
        self._model = model
        self._temperature = temperature
        self._max_tokens = max_tokens
        self._client = OpenAI(api_key=api_key)

    def _get_client(self) -> OpenAI:
        if not self._api_key:
            raise APIKeyMissingError()
        if self._client is None:
            self._client = OpenAI(api_key=self._api_key)
        return self._client

    def _build_messages(
        self,
        content: str,
        content_type: ContentType,
        summary_type: SummaryType,
        language: Language,
        extra_context: Optional[str] = None,
    ) -> list[dict]:
        prompt_template = SUMMARY_PROMPTS.get(summary_type, SUMMARY_PROMPTS[SummaryType.SHORT])
        user_prompt = prompt_template.format(type=content_type.value)
        lang_instr = LANGUAGE_INSTRUCTION.get(language, "Respond in English.")

        user_content = (
            f"{user_prompt}\n\n"
            f"**{content_type.value}**: {content}\n\n"
        )
        if extra_context:
            user_content += f"**Additional context**: {extra_context}\n\n"
        user_content += f"\n{lang_instr}"

        return [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ]

    def stream_summary(
        self,
        content: str,
        content_type: ContentType,
        summary_type: SummaryType,
        language: Language,
        extra_context: Optional[str] = None,
    ) -> Generator[str, None, None]:
        """Yield summary tokens one by one (streaming)."""
        client = self._get_client()
        messages = self._build_messages(content, content_type, summary_type, language, extra_context)
        try:
            stream = client.chat.completions.create(
                model=self._model,
                messages=messages,
                temperature=self._temperature,
                max_tokens=self._max_tokens,
                stream=True,
            )
            for chunk in stream:
                delta = chunk.choices[0].delta
                if delta and delta.content:
                    yield delta.content
        except AuthenticationError as e:
            raise AIServiceError("Invalid API key. Please check your OpenAI API key in Settings.") from e
        except RateLimitError as e:
            raise AIServiceError("OpenAI rate limit exceeded. Please wait and try again.") from e
        except APIError as e:
            raise AIServiceError(f"OpenAI API error: {e}") from e
        except Exception as e:
            raise AIServiceError(f"Unexpected error: {e}") from e

    def generate_summary(
        self,
        content: str,
        content_type: ContentType,
        summary_type: SummaryType,
        language: Language,
        extra_context: Optional[str] = None,
    ) -> str:
        """Generate a full summary (non-streaming)."""
        return "".join(self.stream_summary(content, content_type, summary_type, language, extra_context))

    def stream_chat(
        self,
        messages: list[dict],
        story_context: Optional[str] = None,
    ) -> Generator[str, None, None]:
        """Stream a chat response."""
        client = self._get_client()
        system_content = CHAT_SYSTEM_PROMPT
        if story_context:
            system_content += f"\n\nStory context:\n{story_context[:8000]}"

        full_messages = [{"role": "system", "content": system_content}] + messages
        try:
            stream = client.chat.completions.create(
                model=self._model,
                messages=full_messages,
                temperature=self._temperature,
                max_tokens=self._max_tokens,
                stream=True,
            )
            for chunk in stream:
                delta = chunk.choices[0].delta
                if delta and delta.content:
                    yield delta.content
        except AuthenticationError as e:
            raise AIServiceError("Invalid API key. Please check your OpenAI API key in Settings.") from e
        except RateLimitError as e:
            raise AIServiceError("Rate limit exceeded. Please wait and try again.") from e
        except APIError as e:
            raise AIServiceError(f"OpenAI API error: {e}") from e
        except Exception as e:
            raise AIServiceError(f"Unexpected error: {e}") from e

    def generate_quiz(self, story_context: str, language: Language = Language.ENGLISH) -> Generator[str, None, None]:
        """Generate a quiz about the story."""
        lang_instr = LANGUAGE_INSTRUCTION.get(language, "Respond in English.")
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": (
                f"Generate a fun and educational 10-question multiple-choice quiz about the following story. "
                f"For each question: provide the question, 4 options (A-D), and the correct answer with explanation.\n\n"
                f"Story:\n{story_context[:6000]}\n\n{lang_instr}"
            )},
        ]
        client = self._get_client()
        try:
            stream = client.chat.completions.create(
                model=self._model,
                messages=messages,
                temperature=0.6,
                max_tokens=2000,
                stream=True,
            )
            for chunk in stream:
                delta = chunk.choices[0].delta
                if delta and delta.content:
                    yield delta.content
        except Exception as e:
            raise AIServiceError(f"Quiz generation failed: {e}") from e

    def transcribe_audio(self, file_path: str) -> str:
        """Transcribe an audio or video file using OpenAI Whisper API."""
        client = self._get_client()
        try:
            with open(file_path, "rb") as audio_file:
                transcript = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file
                )
                return transcript.text
        except AuthenticationError as e:
            raise AIServiceError("Invalid API key. Please check your OpenAI API key in Settings.") from e
        except Exception as e:
            raise AIServiceError(f"Transcription failed: {e}") from e

