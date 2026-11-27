"""Validación de rutas y cálculo de nombres de salida (RF-07).

v1.1: rutas relativas canónicas con separador ``/``, UTF-8 normalizado, sin
``.``/``..``/raíz, y re-validación contra el destino en restauración incluso
cuando el manifiesto está autenticado (RF-30 / §3.9 del dictamen).
"""
import re
import unicodedata
from pathlib import Path

from ..config import settings
from ..errors.exceptions import FileNotFoundBVError, InvalidPathError, UnsafePathError


def validate_input_file(path) -> Path:
    try:
        candidate = Path(path).expanduser()
    except (TypeError, ValueError) as exc:
        raise InvalidPathError() from exc
    try:
        resolved = candidate.resolve(strict=True)
    except (OSError, RuntimeError) as exc:
        raise FileNotFoundBVError() from exc
    if not resolved.is_file():
        raise FileNotFoundBVError()
    return resolved


def output_path_for_encrypt(path) -> Path:
    """v1.2 D-1: el individual v2 usa ``.bvault``; ``.enc`` queda para v1."""
    source = Path(path).expanduser()
    return source.with_name(source.name + ".bvault")


def output_path_for_decrypt(path) -> Path:
    """D-10: sufijos deterministas y sin colisión entre [02] y [11].

    - v1 ``.enc``            → ``.dec``
    - v2 individual ``.bvault`` → ``_file.dec``
    - v2 carpeta ``.bvault``    → ``_restored`` (la produce [11], no [02])
    """
    source = Path(path).expanduser()
    if source.name.endswith(".bvault"):
        suffix = "_file.dec"
        stem = source.name[:-len(".bvault")]
    elif source.name.endswith(".enc"):
        suffix = ".dec"
        stem = source.name[:-len(".enc")]
    else:
        suffix = ".dec"
        stem = source.name
    return source.with_name(stem + suffix)


# --- v1.1 ---

def canonical_rel_path(value) -> str:
    """Ruta relativa canónica: NFC, separador ``/``, sin ., .. ni raíz."""
    if not isinstance(value, str) or not value or "\x00" in value:
        raise UnsafePathError()
    text = unicodedata.normalize("NFC", value).replace("\\", "/")
    if text.startswith("/") or re.match(r"^[A-Za-z]:", text):
        raise UnsafePathError()
    parts = text.split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise UnsafePathError()
    if len(text.encode("utf-8")) > settings.MAX_PATH_LEN:
        raise UnsafePathError()
    return text


def safe_resolve_under(destination, rel_path) -> Path:
    """Re-valida una ruta del manifiesto contra el destino (aunque esté autenticado).

    ``resolve()`` sigue enlaces simbólicos existentes: una ruta que escapa del
    destino se rechaza antes de crear o escribir cualquier cosa.
    """
    rel = canonical_rel_path(rel_path)
    base = Path(destination).expanduser().resolve()
    candidate = (base / rel).resolve()
    if candidate != base and base not in candidate.parents:
        raise UnsafePathError()
    return base / rel


def output_path_for_folder_encrypt(path) -> Path:
    source = Path(path).expanduser()
    return source.with_name(source.name + ".bvault")


def output_path_for_folder_decrypt(path) -> Path:
    source = Path(path).expanduser()
    stem = source.name[:-7] if source.name.endswith(".bvault") else source.name
    return source.with_name(stem + "_restored")
