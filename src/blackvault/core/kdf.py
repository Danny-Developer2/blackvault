"""Argon2id opcional: presente como API, NO habilitado en v1 (decisión 3)."""
from ..config import settings
from ..errors.exceptions import KdfNotAvailableError


def is_available() -> bool:
    return settings.ARGON2ID_AVAILABLE


def derive_key_from_password(password: str, salt: bytes, **kwargs) -> bytes:
    raise KdfNotAvailableError()
