"""Generación de material aleatorio con el RNG del SO."""
import os

from ..config import settings


def new_nonce() -> bytes:
    return os.urandom(settings.NONCE_LEN)


def new_key_id() -> bytes:
    return os.urandom(settings.KEY_ID_LEN)


def new_key() -> bytes:
    return os.urandom(settings.KEY_LEN)
