import secrets
import hashlib
from typing import Optional

class SecretKeyValue:
    def __init__(self, value: Optional[str] = None):
        self.value = value or self._generate()

    @staticmethod
    def _generate() -> str:
        """Genera una secret key segura de 64 caracteres"""
        return secrets.token_urlsafe(48)

    @staticmethod
    def hash_secret(secret: str) -> str:
        """Hashea la secret key para almacenamiento seguro"""
        return hashlib.sha256(secret.encode()).hexdigest()

    @staticmethod
    def verify_secret(secret: str, hashed_secret: str) -> bool:
        """Verifica que la secret key coincida con el hash almacenado"""
        return hashlib.sha256(secret.encode()).hexdigest() == hashed_secret

    def __str__(self) -> str:
        return self.value

    def __eq__(self, other) -> bool:
        if isinstance(other, SecretKeyValue):
            return self.value == other.value
        return self.value == other
