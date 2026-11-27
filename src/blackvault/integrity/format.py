"""Cabecera canónica de 57 bytes (F2-STREAMING-FORMAT §2).

Orden: magic(8) | version(2) | suite(1) | flags(1) | key_id(16) |
nonce_len(1) | nonce(12) | header_len(4) | plaintext_len(8) |
metadata_len(4) | metadata(0 en v1). Big-endian. AAD = cabecera exacta.
"""
import struct
from dataclasses import dataclass

from ..config import settings
from ..errors.exceptions import (
    AuthenticationError,
    InvalidFormatError,
    StreamingNotApprovedError,
    UnsupportedVersionError,
)

MAGIC = settings.MAGIC
VERSION = settings.FORMAT_VERSION
SUITE_AES256GCM = 0x01
FLAGS_SINGLE = 0x00


@dataclass(frozen=True)
class Header:
    version: int
    suite: int
    flags: int
    key_id: bytes
    nonce_len: int
    nonce: bytes
    header_len: int
    plaintext_len: int
    metadata_len: int
    metadata: bytes
    raw: bytes  # bytes exactos: se usan como AAD, no se regeneran

    @property
    def algorithm(self) -> str:
        return settings.ALGORITHM


def build_header(key_id: bytes, nonce: bytes, plaintext_len: int, metadata: bytes = b"") -> Header:
    if len(key_id) != settings.KEY_ID_LEN or len(nonce) != settings.NONCE_LEN:
        raise InvalidFormatError()
    if metadata:
        raise InvalidFormatError()
    header_len = settings.HEADER_LEN_V1
    raw = (
        struct.pack(">8sHBB16sB", MAGIC, VERSION, SUITE_AES256GCM, FLAGS_SINGLE, key_id, settings.NONCE_LEN)
        + nonce
        + struct.pack(">IQI", header_len, plaintext_len, 0)
    )
    if len(raw) != header_len:
        raise InvalidFormatError()
    return parse_header(raw)


def parse_header(raw: bytes) -> Header:
    if len(raw) < settings.HEADER_LEN_V1:
        raise AuthenticationError()
    head = raw[: settings.HEADER_LEN_V1]
    if head[:8] != MAGIC:
        raise InvalidFormatError()
    version = struct.unpack_from(">H", head, 8)[0]
    if version != VERSION:
        raise UnsupportedVersionError(
            f"Versión de formato no soportada ({version}); se requiere la versión {VERSION}."
        )
    suite, flags = head[10], head[11]
    if suite != SUITE_AES256GCM:
        raise InvalidFormatError()
    # H-07: en modo de operación única los bits 1-7 están reservados a 0.
    # Sólo el valor exacto 0x01 (streaming) tiene mensaje propio; cualquier
    # otro valor distinto de 0x00 es formato no soportado, incluido 0xFF.
    if flags != FLAGS_SINGLE:
        if flags == 0x01:
            raise StreamingNotApprovedError()
        raise InvalidFormatError()
    key_id = head[12:28]
    nonce_len = head[28]
    nonce = head[29:41]
    header_len, plaintext_len, metadata_len = struct.unpack_from(">IQI", head, 41)
    if nonce_len != settings.NONCE_LEN:
        raise InvalidFormatError()
    if metadata_len != 0 or header_len != settings.HEADER_LEN_V1:
        raise InvalidFormatError()
    if len(key_id) != settings.KEY_ID_LEN or len(nonce) != settings.NONCE_LEN:
        raise InvalidFormatError()
    return Header(
        version, suite, flags, key_id, nonce_len, nonce, header_len,
        plaintext_len, metadata_len, b"", head,
    )


def split_file(data: bytes) -> tuple[Header, bytes]:
    # H-06: truncado y longitud manipulada son un fallo de autenticación,
    # indistinguible del de clave incorrecta. Sólo la versión no soportada
    # conserva un mensaje propio (UnsupportedVersionError en parse_header).
    if len(data) < settings.HEADER_LEN_V1:
        raise AuthenticationError()
    header = parse_header(data[: settings.HEADER_LEN_V1])
    body = data[header.header_len :]
    expected = header.plaintext_len + settings.TAG_LEN
    if len(body) != expected:
        raise AuthenticationError()
    return header, body
