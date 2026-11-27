"""Manifiesto autenticado de carpetas (v1.1 / RF-27, SF-5).

Viaja DENTRO del flujo de chunks, nunca en ``metadata`` (``metadata_len = 0``).
Serialización canónica: ``entry_type(1) || path_len(4) || path(UTF-8 NFC) ||
content_len(8) || content_sha256(32)``. Los directorios vacíos se representan
explícitamente. La acotación de entradas ocurre ANTES de asignar memoria.
"""
import hashlib
import struct
from dataclasses import dataclass

from ..config import settings
from ..errors.exceptions import AuthenticationError, UnsupportedFormatError
from ..files.paths import canonical_rel_path

ENTRY_DIR = 0x01
ENTRY_FILE = 0x02
ENTRY_STRUCT = struct.Struct(">BIQ32s")  # 1 + 4 + 8 + 32 = 45 bytes
_ZERO_DIGEST = b"\x00" * 32


@dataclass(frozen=True)
class ManifestEntry:
    entry_type: int
    path: str
    content_len: int = 0
    content_sha256: bytes = _ZERO_DIGEST

    def __post_init__(self) -> None:
        if self.entry_type not in (ENTRY_DIR, ENTRY_FILE):
            raise UnsupportedFormatError()
        canonical_rel_path(self.path)  # validación temprana de la ruta
        if self.entry_type == ENTRY_DIR and (self.content_len != 0
                                             or self.content_sha256 != _ZERO_DIGEST):
            raise UnsupportedFormatError()
        if self.entry_type == ENTRY_FILE and len(self.content_sha256) != 32:
            raise UnsupportedFormatError()


def iter_manifest(entries):
    """Serializa el manifiesto ENTREGA A ENTREGA, sin payload monolítico (H-2).

    Solo se retiene la lista pequeña de metadatos (acotada por MAX_ENTRIES),
    nunca el contenido de los archivos. Cada ``yield`` es una entrada.
    """
    items = list(entries)
    if len(items) > settings.MAX_ENTRIES:
        raise UnsupportedFormatError()
    yield struct.pack(">I", len(items))
    for entry in items:
        if not isinstance(entry, ManifestEntry):
            raise UnsupportedFormatError()
        path = canonical_rel_path(entry.path).encode("utf-8")
        if len(path) > settings.MAX_PATH_LEN:
            raise UnsupportedFormatError()
        yield ENTRY_STRUCT.pack(
            entry.entry_type, len(path), entry.content_len, entry.content_sha256,
        ) + path


def serialize_manifest(entries: list[ManifestEntry]) -> bytes:
    """Compatibilidad en memoria; la ruta de streaming usa ``iter_manifest``."""
    return b"".join(iter_manifest(entries))


def parse_manifest(data: bytes) -> list[ManifestEntry]:
    """Acota entradas y longitudes ANTES de cualquier asignación de memoria."""
    if not isinstance(data, (bytes, bytearray)) or len(data) < 4:
        raise UnsupportedFormatError()
    count = struct.unpack_from(">I", data, 0)[0]
    if count > settings.MAX_ENTRIES:
        raise UnsupportedFormatError()
    entries: list[ManifestEntry] = []
    offset = 4
    for _ in range(count):
        if offset + ENTRY_STRUCT.size > len(data):
            raise UnsupportedFormatError()
        entry_type, path_len, content_len, digest = ENTRY_STRUCT.unpack_from(data, offset)
        offset += ENTRY_STRUCT.size
        if path_len == 0 or path_len > settings.MAX_PATH_LEN:
            raise UnsupportedFormatError()
        if offset + path_len > len(data):
            raise UnsupportedFormatError()
        try:
            path = bytes(data[offset:offset + path_len]).decode("utf-8", errors="strict")
        except UnicodeDecodeError as exc:
            raise UnsupportedFormatError() from exc
        offset += path_len
        entries.append(ManifestEntry(entry_type, canonical_rel_path(path),
                                     content_len, digest))
    if offset != len(data):
        raise UnsupportedFormatError()
    return entries


def wrap_payload(manifest_bytes: bytes, file_contents: list[bytes]) -> bytes:
    """Prefijo del manifiesto + manifest_bytes + contenido encadenado."""
    return (struct.pack(">Q", len(manifest_bytes)) + manifest_bytes
            + b"".join(file_contents))


def unwrap_payload(payload: bytes) -> tuple[bytes, bytes]:
    """Devuelve ``(manifest_bytes, concatenación de contenidos)``."""
    if not isinstance(payload, (bytes, bytearray)) or len(payload) < 8:
        raise UnsupportedFormatError()
    manifest_len = struct.unpack_from(">Q", payload, 0)[0]
    if manifest_len > settings.STREAM_MAX_FILE_SIZE or 8 + manifest_len > len(payload):
        raise UnsupportedFormatError()
    return bytes(payload[8:8 + manifest_len]), bytes(payload[8 + manifest_len:])


def build_from_entries(entries: list[ManifestEntry], contents: list[bytes]) -> bytes:
    """Comprueba coherencia longitud/hash antes de construir el payload."""
    files = [entry for entry in entries if entry.entry_type == ENTRY_FILE]
    if len(files) != len(contents):
        raise AuthenticationError()
    for entry, content in zip(files, contents):
        if len(content) != entry.content_len or hashlib.sha256(content).digest() != entry.content_sha256:
            raise AuthenticationError()
    return wrap_payload(serialize_manifest(entries), contents)
