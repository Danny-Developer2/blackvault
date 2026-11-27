"""Caso de uso [01] Encrypt File — streaming v2 (v1.2).

Cualquier archivo regular, de cualquier tipo y hasta ``STREAM_MAX_FILE_SIZE``
(8 GiB por defecto), se cifra con el pipeline v2 aprobado: chunks alineados,
escritura incremental a temporal y promoción atómica solo tras verificar
todos los tags y el commit. Sin acumular el payload en memoria, sin sniffing
y sin filtro por extensión o contenido.

La guarda de espacio se ejecuta ANTES de crear el temporal (C-3) y el factor
se valida ANTES de cualquier lectura (C-6). El hook de medición se inyecta
AQUÍ, en la capa de servicios, nunca en ``core/``.
"""
from pathlib import Path

from .. import core
from ..config import settings
from ..errors.exceptions import UnsupportedFormatError
from ..files.paths import output_path_for_encrypt, validate_input_file
from ..files.space import ensure_free_space, validate_space_factor
from ..keys.key import KeyMaterial
from ..logging.secure_logger import log_event


def _iter_plain_chunks(source: Path, chunk_size: int, total: int):
    """Iterador de chunks alineados; el archivo vacío produce un chunk vacío."""
    with open(source, "rb") as handle:
        while True:
            piece = handle.read(chunk_size)
            if not piece:
                break
            yield piece
    if total == 0:
        yield b""


class EncryptionService:
    def encrypt_file(
        self, source, key: KeyMaterial, overwrite: bool = False, *,
        hook=None, allocator=None, chunk_size=None, destination=None,
    ) -> Path:
        validate_space_factor()  # C-6: rechazo operativo antes de leer nada
        original = validate_input_file(source)
        chunk_size = int(chunk_size) if chunk_size is not None else settings.DEFAULT_CHUNK_SIZE
        if not 1 <= chunk_size <= settings.MAX_CHUNK_SIZE:
            raise UnsupportedFormatError()
        total = original.stat().st_size
        if not 0 <= total <= settings.STREAM_MAX_FILE_SIZE:
            raise UnsupportedFormatError()  # cota explícita, nunca error de espacio
        destination = (Path(destination).expanduser() if destination is not None
                       else output_path_for_encrypt(original))
        ensure_free_space(destination, total)  # C-3: antes de cualquier temporal
        count = max(1, (total + chunk_size - 1) // chunk_size)
        if hook is not None:
            hook("encrypt_start", {"size": total, "chunk_size": chunk_size})

        core.streaming.encrypt_stream_to_file(
            key.key, key.key_id, _iter_plain_chunks(original, chunk_size, total),
            destination, total=total, count=count, kind=settings.KIND_FILE,
            chunk_size=chunk_size, entry_count=0, allocator=allocator,
            overwrite=overwrite,
        )
        if hook is not None:
            hook("encrypt_done", {"size": total, "chunk_size": chunk_size})
        log_event(
            "encrypt_ok", path=str(original), destination=str(destination),
            key_id=key.key_id.hex(), size=total, version=settings.FORMAT_VERSION_V2,
        )
        return destination
