"""Parámetros globales. NUNCA contiene secretos (RNF-02)."""
import os
from pathlib import Path

APP_NAME = "BLACKVAULT"
VERSION = "1.2.0"  # QA-03: versión de la aplicación (el formato v1 sigue siendo FORMAT_VERSION = 1)
FORMAT_VERSION = 1
ALGORITHM = "AES-256-GCM"
KEY_LEN = 32
KEY_ID_LEN = 16
NONCE_LEN = 12
TAG_LEN = 16
MAGIC = b"BLACKVLT"
HEADER_LEN_V1 = 57
# Límite operativo de la operación única (v1.0): 64 MiB. Por encima se usa
# streaming autenticado (activado en v1.1 tras el cierre de Seguridad).
MAX_FILE_SIZE = 64 * 1024 * 1024
ARGON2ID_AVAILABLE = False
# Barrera de producto: activada por Seguridad el 2026-11-27 tras el cierre final
# de condiciones (docs/reviews/V11-SEC-FINAL-CLOSURE.md). Las pruebas NO la
# conmutan: el valor real del producto es True y [10]/[11] estan disponibles.
STREAMING_APPROVED = True

# --- v1.1: formato congelado de Fase 3 (spec §15.4 SF-1..SF-5) ---
FORMAT_VERSION_V2 = 2
KIND_FILE = 0x01
KIND_FOLDER = 0x02
FLAGS_STREAM = 0x00  # máscara estricta: cualquier otro valor se rechaza
NONCE_PREFIX_LEN = 4  # R aleatorio de 32 bits (defensa en profundidad)
NONCE_COUNTER_LEN = 8  # contador GLOBAL y MONOTONO por clave de 64 bits
GCM_INVOCATION_BUDGET = 2 ** 32  # min(2^64, 2^32) invocaciones por clave
DEFAULT_CHUNK_SIZE = 1024 * 1024  # 1 MiB
MAX_CHUNK_SIZE = 64 * 1024 * 1024  # 64 MiB
MAX_CHUNK_COUNT = 2 ** 32 - 1
MAX_ENTRIES = 100000
MAX_PATH_LEN = 4096
# v1.2 C-1 / D-9: cota operativa ampliada de 2 GiB a 8 GiB. NO se elimina:
# es la frontera explícita frente a abuso de recursos (C-03/v1.1-8), no una
# fijación SF. Los archivos por encima se rechazan con UnsupportedFormatError
# de COTA, mensaje distinto del de espacio insuficiente.
STREAM_MAX_FILE_SIZE = int(
    os.environ.get("BLACKVAULT_STREAM_MAX_FILE_SIZE", str(8 * 1024 ** 3))
)

# v1.2 C-6 / D-2: guarda de espacio compartida. Factor por defecto 2.0,
# mínimo 1.0. Reducir el factor disminuye el margen y aumenta el riesgo de
# fallo a mitad de operación; nunca se omite el margen fijo de 64 MiB.
SPACE_FACTOR_DEFAULT = 2.0
SPACE_FACTOR_MIN = 1.0
SPACE_MARGIN_BYTES = 64 * 1024 * 1024


def get_space_factor() -> float:
    """Valor configurado de ``BLACKVAULT_SPACE_FACTOR`` (sin validar).

    La validación operativa vive en ``files/space.py``: los valores < 1.0 se
    rechazan antes de cualquier lectura o creación de temporales. Un valor
    menor al mínimo reduce el margen y aumenta el riesgo de fallo a mitad
    de operación; la conversión inválida se trata ahí como error operativo.
    """
    raw = os.environ.get("BLACKVAULT_SPACE_FACTOR")
    if raw is None or raw == "":
        return SPACE_FACTOR_DEFAULT
    return float(raw)


def get_nonce_state_dir() -> Path:
    """Estado persistente del contador global de nonce (F-04 / C-01)."""
    override = os.environ.get("BLACKVAULT_NONCE_STATE_DIR")
    if override:
        return Path(override).expanduser()
    return Path.home() / ".blackvault" / "nonce-state"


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
