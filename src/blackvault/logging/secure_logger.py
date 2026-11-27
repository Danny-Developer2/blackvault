"""Logger con redacción CAMPO POR CAMPO (SPEC §10.1, RNF-02, H-08).

Sólo se serializan campos allowlist. La redacción sustituye el valor del
campo sensible, nunca el mensaje completo, de modo que se conserva la
trazabilidad de eventos de clave (``key_id`` permitido) exigida por CA-04.
Los nombres de evento propios están en una allowlist y se conservan tal cual
(S-02); los nombres desconocidos se redactan en modo fail-closed.

El directorio se resuelve en cada acceso: ``BLACKVAULT_LOG_DIR`` permite
aislar los logs de prueba y evita depender de la ruta de instalación (H-13).
"""
import json
import logging
import re
from datetime import datetime, timezone

from ..config import settings

_FORBIDDEN = re.compile(
    r"(key(?!_id)|password|passphrase|secret|nonce|token|credential|base64|b64|material)",
    re.IGNORECASE,
)
# Material real: Base64 de 32 bytes (44 chars, '=' final) o su hex de 64 chars.
_SECRET_VALUE = re.compile(r"(?:[A-Za-z0-9+/]{43}=|[0-9a-fA-F]{64})")
_ALLOWED = {
    "event", "path", "key_id", "size", "version", "algorithm",
    "result", "detail", "flag", "count", "destination",
}
# Nombres de evento heredados: se reescriben a su forma canónica.
_EVENT_ALIASES = {
    "key_generated": "material_created",
    "key_imported": "material_imported",
    "key_exported": "material_exported",
}
# Allowlist de eventos propios de la aplicación (S-02): son identificadores
# fijos emitidos por el código, NO valores de campo. Se conservan literalmente
# para no perder la distinción generación/importación/exportación (CA-04).
# La regex _FORBIDDEN se aplica sólo a campos; a un evento desconocido se le
# aplica igualmente (fail-closed), nunca a un evento de la allowlist.
_SAFE_EVENTS = frozenset({
    "material_created", "material_imported", "material_exported",
    "encrypt_ok", "decrypt_ok", "verify_ok", "file_info",
    "operation_rejected", "internal_error",
}) | frozenset(_EVENT_ALIASES.values())
_LOGGER = None
_LOGGER_DIR = None


def _safe_event(event) -> str:
    name = str(event)[:80]
    if name in _EVENT_ALIASES:
        name = _EVENT_ALIASES[name]
    if name in _SAFE_EVENTS:
        # Evento conocido: se conserva el nombre, aunque contenga "material".
        # Nunca se aplica _FORBIDDEN al nombre de un evento permitido (S-02).
        return name
    return _FORBIDDEN.sub("redacted", name)


def _safe_value(field: str, value) -> str:
    text = str(value)[:200]
    if _FORBIDDEN.search(field) or _SECRET_VALUE.search(text):
        return "[REDACTADO]"
    return text


def get_logger() -> logging.Logger:
    global _LOGGER, _LOGGER_DIR
    log_dir = settings.get_log_dir()
    if _LOGGER is not None and _LOGGER_DIR == log_dir:
        return _LOGGER
    logger = logging.getLogger("blackvault")
    logger.setLevel(logging.INFO)
    logger.propagate = False
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        try:
            handler.close()
        except OSError:
            pass
    log_dir.mkdir(parents=True, exist_ok=True)
    handler = logging.FileHandler(log_dir / "blackvault.log", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
    _LOGGER = logger
    _LOGGER_DIR = log_dir
    return logger


def log_event(event: str, **fields) -> None:
    """Registra un evento con los campos permitidos, redactados individualmente."""
    payload = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "event": _safe_event(event),
    }
    payload.update(
        {k: _safe_value(k, v) for k, v in fields.items() if k.lower() in _ALLOWED}
    )
    get_logger().info(json.dumps(payload, ensure_ascii=False))
