"""Lectura acotada. NO es streaming: sólo impone el límite documentado."""
from pathlib import Path

from ..config import settings
from ..errors.exceptions import FileTooLargeError, FileNotFoundBVError


def read_bounded(path, limit: int | None = None) -> bytes:
    limit = settings.MAX_FILE_SIZE if limit is None else limit
    source = Path(path).expanduser()
    if not source.is_file():
        raise FileNotFoundBVError()
    if source.stat().st_size > limit:
        raise FileTooLargeError()
    data = source.read_bytes()
    if len(data) > limit:
        raise FileTooLargeError()
    return data
