"""
Encryption service using Fernet symmetric encryption.
Used to securely store OpenAI API keys in the database.
"""
from __future__ import annotations

import os
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken

from app.core.exceptions import EncryptionError
from config.settings import settings


class EncryptionService:
    """Fernet-based encryption for sensitive data like API keys."""

    def __init__(self):
        self._key = self._load_or_create_key()
        self._fernet = Fernet(self._key)

    def _load_or_create_key(self) -> bytes:
        key_file: Path = settings.encryption_key_file
        if key_file.exists():
            return key_file.read_bytes()
        else:
            key = Fernet.generate_key()
            key_file.write_bytes(key)
            # Restrict permissions on Unix
            try:
                os.chmod(key_file, 0o600)
            except (OSError, AttributeError):
                pass
            return key

    def encrypt(self, plaintext: str) -> str:
        """Encrypt a string and return a base64 token."""
        try:
            return self._fernet.encrypt(plaintext.encode()).decode()
        except Exception as e:
            raise EncryptionError(f"Encryption failed: {e}") from e

    def decrypt(self, token: str) -> str:
        """Decrypt a Fernet token and return the original string."""
        try:
            return self._fernet.decrypt(token.encode()).decode()
        except InvalidToken as e:
            raise EncryptionError("Decryption failed: invalid or corrupted token.") from e
        except Exception as e:
            raise EncryptionError(f"Decryption failed: {e}") from e
