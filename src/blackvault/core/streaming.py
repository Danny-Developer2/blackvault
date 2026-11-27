"""BLOQUEADO hasta revisión criptográfica (decisión 5 / condición C2).

No hay implementación ni simulación de streaming. Estas funciones son
únicamente barreras explícitas que fallan de forma segura si se invocan.
"""
from ..config import settings
from ..errors.exceptions import StreamingNotApprovedError


def require_approval() -> None:
    if not settings.STREAMING_APPROVED:
        raise StreamingNotApprovedError()


def encrypt_stream(*args, **kwargs):
    require_approval()
    raise StreamingNotApprovedError()


def decrypt_stream(*args, **kwargs):
    require_approval()
    raise StreamingNotApprovedError()
