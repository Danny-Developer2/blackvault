"""Casos de uso [07] File Information y [08] Key Information."""
from ..config import settings
from ..files.io_stream import read_bounded
from ..files.paths import validate_input_file
from ..integrity import verifier
from ..integrity.format import HEADER_LEN_V2, peek_version
from ..logging.secure_logger import log_event
from .key_service import KeyService


class InfoService:
    def __init__(self, key_service: KeyService):
        self.key_service = key_service

    def file_info(self, source, key=None) -> dict:
        original = validate_input_file(source)
        if peek_version(original) == settings.FORMAT_VERSION_V2:
            with open(original, "rb") as handle:
                raw = handle.read(HEADER_LEN_V2)
            header = verifier.structural_check_v2(raw)
            # D-3: sin clave, los campos NO se presentan como fiables. Con
            # clave se ejecuta la MISMA autenticidad streaming que [06].
            verified = False
            if key is not None:
                verifier.verify_v2_stream(original, key.key, key.key_id)
                verified = True
            log_event("file_info", path=str(original), version=2, verified=verified)
            return {
                "magic": raw[:8].decode("ascii"),
                "version": 2,
                "algorithm": header.algorithm,
                "suite": header.suite,
                "flags": header.flags,
                "kind": header.kind,
                "mode": "folder-streaming" if header.kind == settings.KIND_FOLDER
                        else "file-streaming",
                "key_id": header.key_id.hex(),
                "nonce_len": header.nonce_len,
                "header_len": header.header_len,
                "metadata_len": header.metadata_len,
                "plaintext_len": header.plaintext_len,
                "chunk_size": header.chunk_size,
                "chunk_count": header.chunk_count,
                "entry_count": header.entry_count,
                "supported": True,
                "autenticidad": "verificada" if verified else "sin verificar",
                "verified": verified,
                "confiable": verified,
                "advertencia": (
                    "Campos sin verificar: no se presenta integridad comprobada; "
                    "use [06] con la clave para verificar."
                    if not verified else ""
                ),
            }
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
            "autenticidad": "sin verificar",
            "verified": False,
            "confiable": False,
        }

    def key_info(self, key_id) -> dict:
        return self.key_service.key_info(key_id)
