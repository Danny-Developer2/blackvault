"""Validación de rutas y cálculo de nombres de salida (RF-07)."""
from pathlib import Path

from ..errors.exceptions import FileNotFoundBVError, InvalidPathError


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
    source = Path(path).expanduser()
    return source.with_name(source.name + ".enc")


def output_path_for_decrypt(path) -> Path:
    source = Path(path).expanduser()
    name = source.name[:-4] + ".dec" if source.name.endswith(".enc") else source.name + ".dec"
    return source.with_name(name)
