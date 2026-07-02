"""Custom application exceptions."""
from __future__ import annotations


class AppError(Exception):
    """Base application error."""
    def __init__(self, message: str, code: str = "APP_ERROR"):
        super().__init__(message)
        self.message = message
        self.code = code


class AIServiceError(AppError):
    """Raised when the AI service fails."""
    def __init__(self, message: str):
        super().__init__(message, "AI_SERVICE_ERROR")


class APIKeyMissingError(AppError):
    """Raised when the OpenAI API key is not configured."""
    def __init__(self):
        super().__init__(
            "OpenAI API key is not set. Please configure it in Settings.",
            "API_KEY_MISSING",
        )


class FileParseError(AppError):
    """Raised when a file cannot be parsed."""
    def __init__(self, path: str, reason: str):
        super().__init__(f"Cannot parse '{path}': {reason}", "FILE_PARSE_ERROR")
        self.path = path


class DatabaseError(AppError):
    """Raised for database operation failures."""
    def __init__(self, message: str):
        super().__init__(message, "DATABASE_ERROR")


class EncryptionError(AppError):
    """Raised when encryption/decryption fails."""
    def __init__(self, message: str):
        super().__init__(message, "ENCRYPTION_ERROR")


class ValidationError(AppError):
    """Raised for invalid user input."""
    def __init__(self, field: str, message: str):
        super().__init__(f"Validation error on '{field}': {message}", "VALIDATION_ERROR")
        self.field = field


class ExportError(AppError):
    """Raised when export fails."""
    def __init__(self, message: str):
        super().__init__(message, "EXPORT_ERROR")
