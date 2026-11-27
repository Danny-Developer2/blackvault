"""Caso de uso [01] Encrypt File."""
from pathlib import Path

from .. import core
from ..config import settings
from ..errors.exceptions import BlackVaultError
from ..files.io_stream import read_bounded
from ..files.paths import output_path_for_encrypt, validate_input_file
from ..files.safe_write import atomic_write_bytes
from ..integrity.format import build_header
from ..keys.key import KeyMaterial
from ..logging.secure_logger import log_event


class EncryptionService:
    def encrypt_file(self, source, key: KeyMaterial, overwrite: bool = False) -> Path:
        original = validate_input_file(source)
        plaintext = read_bounded(original)
        header = build_header(key.key_id, core.nonce.new_nonce(), len(plaintext))
        blob = header.raw + core.aead.encrypt(key.key, header.nonce, plaintext, header.raw)
        destination = output_path_for_encrypt(original)
        atomic_write_bytes(destination, blob, overwrite=overwrite)
        log_event(
            "encrypt_ok", path=str(original), destination=str(destination),
            key_id=key.key_id.hex(), size=len(plaintext), version=settings.FORMAT_VERSION,
        )
        return destination
