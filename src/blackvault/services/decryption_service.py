"""Caso de uso [02] Decrypt File."""
from pathlib import Path

from .. import core
from ..config import settings
from ..errors.exceptions import AuthenticationError
from ..files.io_stream import read_bounded
from ..files.paths import output_path_for_decrypt, validate_input_file
from ..files.safe_write import atomic_write_bytes
from ..integrity.format import split_file
from ..keys.key import KeyMaterial
from ..logging.secure_logger import log_event


class DecryptionService:
    def decrypt_file(self, source, key: KeyMaterial, overwrite: bool = False) -> Path:
        original = validate_input_file(source)
        data = read_bounded(original, limit=settings.MAX_FILE_SIZE + 1024)
        header, body = split_file(data)
        if header.key_id != key.key_id:
            raise AuthenticationError()
        plaintext = core.aead.decrypt(key.key, header.nonce, body, header.raw)
        destination = output_path_for_decrypt(original)
        # La salida se crea SOLO después de verificar la etiqueta GCM.
        atomic_write_bytes(destination, plaintext, overwrite=overwrite)
        log_event(
            "decrypt_ok", path=str(original), destination=str(destination),
            key_id=key.key_id.hex(), size=len(plaintext), version=header.version,
        )
        return destination
