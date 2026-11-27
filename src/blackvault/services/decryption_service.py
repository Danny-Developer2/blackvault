"""Caso de uso [02] Decrypt File — v2 streaming, v1 sin degradación (v1.2).

``peek_version`` enruta: ``0x0002`` → ``decrypt_stream_to_file`` (un reader,
escritura incremental a temporal, promoción solo tras todos los tags y el
commit); ``0x0001`` → analizador v1 separado, sin conversión. Sin sniffing,
sin filtro por extensión y sin acumular el payload v2 en memoria.

La guarda de espacio se ejecuta ANTES de crear cualquier temporal (C-3) y el
factor se valida ANTES de cualquier lectura (C-6).
"""
from pathlib import Path

from .. import core
from ..config import settings
from ..errors.exceptions import AuthenticationError, UnsupportedFormatError
from ..files.io_stream import read_bounded
from ..files.paths import output_path_for_decrypt, validate_input_file
from ..files.safe_write import atomic_write_bytes
from ..files.space import ensure_free_space, validate_space_factor
from ..integrity import format as fmt
from ..integrity.format import split_file
from ..keys.key import KeyMaterial
from ..logging.secure_logger import log_event


class DecryptionService:
    def decrypt_file(
        self, source, key: KeyMaterial, overwrite: bool = False, *, hook=None,
        destination=None,
    ) -> Path:
        validate_space_factor()  # C-6: antes de cualquier lectura
        original = validate_input_file(source)
        version = fmt.peek_version(original)

        if version == settings.FORMAT_VERSION_V2:
            with open(original, "rb") as handle:
                header = fmt.parse_header_v2(handle.read(fmt.HEADER_LEN_V2))
            if header.kind != settings.KIND_FILE:
                # El contenedor de carpeta se procesa con [11], no con [02].
                raise UnsupportedFormatError()
            destination = (Path(destination).expanduser() if destination is not None
                           else output_path_for_decrypt(original))
            ensure_free_space(destination, header.plaintext_len)
            if hook is not None:
                hook("decrypt_start", {"size": header.plaintext_len})
            core.streaming.decrypt_stream_to_file(
                key.key, key.key_id, original, destination, overwrite=overwrite,
            )
            if hook is not None:
                hook("decrypt_done", {"size": header.plaintext_len})
            log_event(
                "decrypt_ok", path=str(original), destination=str(destination),
                key_id=key.key_id.hex(), size=header.plaintext_len,
                version=settings.FORMAT_VERSION_V2,
            )
            return destination

        # v1: analizador separado y sin degradación; se mantiene la ruta
        # original de operación única con su límite documentado de 64 MiB.
        data = read_bounded(original, limit=settings.MAX_FILE_SIZE + 1024)
        header, body = split_file(data)
        if header.key_id != key.key_id:
            raise AuthenticationError()
        plaintext = core.aead.decrypt(key.key, header.nonce, body, header.raw)
        destination = (Path(destination).expanduser() if destination is not None
                       else output_path_for_decrypt(original))
        ensure_free_space(destination, len(plaintext))
        atomic_write_bytes(destination, plaintext, overwrite=overwrite)
        log_event(
            "decrypt_ok", path=str(original), destination=str(destination),
            key_id=key.key_id.hex(), size=len(plaintext), version=header.version,
        )
        return destination
