"""Caso de uso [06] Verify Encrypted File."""
from pathlib import Path

from ..config import settings
from ..files.io_stream import read_bounded
from ..files.paths import validate_input_file
from ..integrity import verifier
from ..integrity.format import peek_version
from ..integrity.verifier import VerificationResult
from ..keys.key import KeyMaterial
from ..logging.secure_logger import log_event


class VerificationService:
    def verify_file(self, source, key: KeyMaterial, *, hook=None) -> VerificationResult:
        original = validate_input_file(source)
        if peek_version(original) == settings.FORMAT_VERSION_V2:
            # C-5: una sola autenticidad, streaming, sin entrega de contenido.
            # Sin read_bounded(4 GiB), sin BytesIO y sin require_approval().
            if hook is not None:
                hook("verify_start", {})
            result = verifier.verify_v2_stream(original, key.key, key.key_id)
            if hook is not None:
                hook("verify_done", {})
            log_event("verify_ok", path=str(original), key_id=key.key_id.hex(),
                      version=2, count=result.header.chunk_count, result="autentico")
            return result
        data = read_bounded(original, limit=settings.MAX_FILE_SIZE + 1024)
        result = verifier.verify(data, key.key, key.key_id)
        log_event(
            "verify_ok", path=str(original), key_id=key.key_id.hex(),
            version=result.header.version, result="autentico",
        )
        return result
