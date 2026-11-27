"""Casos de uso [07] File Information y [08] Key Information."""
from ..config import settings
from ..files.io_stream import read_bounded
from ..files.paths import validate_input_file
from ..integrity import verifier
from ..logging.secure_logger import log_event
from .key_service import KeyService


class InfoService:
    def __init__(self, key_service: KeyService):
        self.key_service = key_service

    def file_info(self, source) -> dict:
        original = validate_input_file(source)
        data = read_bounded(original, limit=settings.MAX_FILE_SIZE + 1024)
        header = verifier.structural_check(data)  # sin descifrar contenido
        log_event("file_info", path=str(original), version=header.version)
        return {
            "magic": header.raw[:8].decode("ascii"),
            "version": header.version,
            "algorithm": header.algorithm,
            "suite": header.suite,
            "flags": header.flags,
            "mode": "single-operation" if not (header.flags & 0x01) else "streaming (bloqueado)",
            "key_id": header.key_id.hex(),
            "nonce_len": header.nonce_len,
            "header_len": header.header_len,
            "metadata_len": header.metadata_len,
            "plaintext_len": header.plaintext_len,
            "file_size": len(data),
            "supported": header.version == settings.FORMAT_VERSION,
        }

    def key_info(self, key_id) -> dict:
        return self.key_service.key_info(key_id)
