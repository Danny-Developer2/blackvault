"""Parámetros globales. NUNCA contiene secretos (RNF-02)."""
import os
from pathlib import Path

APP_NAME = "BLACKVAULT"
VERSION = "1.0.0"
FORMAT_VERSION = 1
ALGORITHM = "AES-256-GCM"
KEY_LEN = 32
KEY_ID_LEN = 16
NONCE_LEN = 12
TAG_LEN = 16
MAGIC = b"BLACKVLT"
HEADER_LEN_V1 = 57
# Límite documentado (Nivel 2): 64 MiB. Registrado en DECISIONS.md; por encima,
# streaming pendiente de aprobación de Seguridad (no implementado en v1).
MAX_FILE_SIZE = 64 * 1024 * 1024
ARGON2ID_AVAILABLE = False
STREAMING_APPROVED = False


def get_keystore_dir() -> Path:
    override = os.environ.get("BLACKVAULT_KEYSTORE")
    if override:
        return Path(override).expanduser()
    return Path.home() / ".blackvault" / "keys"


def get_log_dir() -> Path:
    """Directorio de logs: ``BLACKVAULT_LOG_DIR`` o, por defecto, ``<proyecto>/logs``."""
    override = os.environ.get("BLACKVAULT_LOG_DIR")
    if override:
        return Path(override).expanduser()
    # src/blackvault/config/settings.py -> raíz del proyecto = parents[3]
    return Path(__file__).resolve().parents[3] / "logs"
