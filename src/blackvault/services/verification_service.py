"""Caso de uso [06] Verify Encrypted File."""
from pathlib import Path

from ..config import settings
from ..files.io_stream import read_bounded
from ..files.paths import validate_input_file
from ..integrity import verifier
from ..integrity.verifier import VerificationResult
from ..keys.key import KeyMaterial
from ..logging.secure_logger import log_event


class VerificationService:
    def verify_file(self, source, key: KeyMaterial) -> VerificationResult:
        original = validate_input_file(source)
        data = read_bounded(original, limit=settings.MAX_FILE_SIZE + 1024)
        result = verifier.verify(data, key.key, key.key_id)
        log_event(
            "verify_ok", path=str(original), key_id=key.key_id.hex(),
            version=result.header.version, result="autentico",
        )
        return result
