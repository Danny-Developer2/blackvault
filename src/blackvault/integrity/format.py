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
    UnsupportedFormatError,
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


# ---------------------------------------------------------------------------
# v1.1 / formato de streaming (versión 0x0002) — SF-4 / RF-34 / F-06
# ---------------------------------------------------------------------------
# ÚNICA función de serialización canónica. ``header_len`` se DERIVA de ella
# (8+2+1+1+1+16+1+12+4+8+4+8+8+4 = 78). Está PROHIBIDO el literal 69 y
# duplicar la longitud a mano. ``raw`` se conserva byte a byte para el AAD.
HEADER_V2_STRUCT = struct.Struct(">8sHBBB16sB12sIQIQQI")
HEADER_LEN_V2 = HEADER_V2_STRUCT.size  # 78, derivado — nunca literal

AAD_CHUNK_DOMAIN = b"BVCHNK01"
COMMIT_DOMAIN = b"BVCMIT01"

KIND_FILE = settings.KIND_FILE
KIND_FOLDER = settings.KIND_FOLDER
FLAGS_STREAM = settings.FLAGS_STREAM


@dataclass(frozen=True)
class HeaderV2:
    version: int
    suite: int
    kind: int
    flags: int
    key_id: bytes
    nonce_len: int
    nonce: bytes          # R(4) || uint64_be(contador GLOBAL) del primer chunk
    header_len: int
    plaintext_len: int
    chunk_size: int
    chunk_count: int
    entry_count: int
    metadata_len: int
    raw: bytes            # bytes exactos leídos: AAD, jamás re-serializado

    @property
    def algorithm(self) -> str:
        return settings.ALGORITHM


def build_header_v2(
    key_id: bytes,
    nonce: bytes,
    plaintext_len: int,
    chunk_size: int,
    chunk_count: int,
    entry_count: int = 0,
    kind: int = KIND_FILE,
) -> HeaderV2:
    raw = HEADER_V2_STRUCT.pack(
        MAGIC,
        settings.FORMAT_VERSION_V2,
        SUITE_AES256GCM,
        kind,
        FLAGS_STREAM,
        key_id,
        settings.NONCE_LEN,
        nonce,
        HEADER_LEN_V2,
        plaintext_len,
        chunk_size,
        chunk_count,
        entry_count,
        0,  # metadata_len: el manifiesto viaja en el flujo de chunks (SF-5)
    )
    return parse_header_v2(raw)


def validate_header_v2(header: HeaderV2) -> None:
    """Cotas y campos validados ANTES de cualquier bucle o asignación (F-06)."""
    if header.raw[:8] != MAGIC:
        raise UnsupportedFormatError()
    if header.version != settings.FORMAT_VERSION_V2:
        raise UnsupportedFormatError()
    if header.suite != SUITE_AES256GCM:
        raise UnsupportedFormatError()
    if header.kind not in (KIND_FILE, KIND_FOLDER):
        raise UnsupportedFormatError()
    if header.flags != FLAGS_STREAM:  # máscara estricta (F-09)
        raise UnsupportedFormatError()
    if header.nonce_len != settings.NONCE_LEN or len(header.nonce) != settings.NONCE_LEN:
        raise UnsupportedFormatError()
    if header.header_len != HEADER_LEN_V2 or header.metadata_len != 0:
        raise UnsupportedFormatError()
    if len(header.key_id) != settings.KEY_ID_LEN:
        raise UnsupportedFormatError()
    if not 1 <= header.chunk_size <= settings.MAX_CHUNK_SIZE:
        raise UnsupportedFormatError()
    if not 1 <= header.chunk_count <= settings.MAX_CHUNK_COUNT:
        raise UnsupportedFormatError()
    if header.plaintext_len > settings.STREAM_MAX_FILE_SIZE:
        raise UnsupportedFormatError()
    if not 0 <= header.entry_count <= settings.MAX_ENTRIES:
        raise UnsupportedFormatError()
    if header.kind == KIND_FILE and header.entry_count != 0:
        raise UnsupportedFormatError()
    expected = 1 if header.plaintext_len == 0 else (
        (header.plaintext_len + header.chunk_size - 1) // header.chunk_size
    )
    if header.chunk_count != expected:
        raise UnsupportedFormatError()


def parse_header_v2(raw: bytes) -> HeaderV2:
    """Analizador SEPARADO para v2; nunca reinterpreta un .enc v1 (CTO-5)."""
    if not isinstance(raw, (bytes, bytearray)) or len(raw) < HEADER_LEN_V2:
        raise AuthenticationError()
    exact = bytes(raw[:HEADER_LEN_V2])
    (
        magic, version, suite, kind, flags, key_id, nonce_len, nonce,
        header_len, plaintext_len, chunk_size, chunk_count, entry_count,
        metadata_len,
    ) = HEADER_V2_STRUCT.unpack(exact)
    if magic != MAGIC:
        raise UnsupportedFormatError()
    header = HeaderV2(
        version, suite, kind, flags, key_id, nonce_len, nonce, header_len,
        plaintext_len, chunk_size, chunk_count, entry_count, metadata_len, exact,
    )
    validate_header_v2(header)
    return header


def peek_version(path) -> int | None:
    """Solo lectura: versión de la cabecera para enrutar v1/v2 sin degradar."""
    try:
        with open(path, "rb") as handle:
            head = handle.read(HEADER_V2_STRUCT.size)
    except OSError:
        return None
    if len(head) < 10 or head[:8] != MAGIC:
        return None
    return struct.unpack_from(">H", head, 8)[0]


def parse_stream_body(body: bytes, header: HeaderV2) -> tuple[list[tuple[int, int, bytes]], bytes]:
    """Parsea exactamente ``chunk_count`` registros + etiqueta de commit.

    Cualquier anomalía estructural dentro del cuerpo (índice, longitud,
    truncado o bytes añadidos) es manipulación: mensaje uniforme de
    autenticidad, indistinguible de clave incorrecta (RF-36).
    """
    records: list[tuple[int, int, bytes]] = []
    offset = 0
    total = len(body)
    for expected_index in range(header.chunk_count):
        if offset + 12 > total:
            raise AuthenticationError()
        index, clen = struct.unpack_from(">QI", body, offset)
        offset += 12
        if index != expected_index or clen > header.chunk_size:
            raise AuthenticationError()
        end = offset + clen + settings.TAG_LEN
        if end > total:
            raise AuthenticationError()
        records.append((index, clen, body[offset:end]))
        offset = end
    remaining = total - offset
    if remaining != settings.TAG_LEN:  # exactamente la etiqueta de commit
        raise AuthenticationError()
    if sum(clen for _, clen, _ in records) != header.plaintext_len:
        raise AuthenticationError()
    return records, body[offset:]


class StreamBodyReader:
    """Lector INCREMENTAL del cuerpo v2: un registro a la vez, sin listas.

    H-2: reemplaza a ``parse_stream_body`` en la ruta de streaming. Mantiene
    memoria O(chunk_size) porque cada registro se descarta después de usarlo.
    El atributo ``commit_tag`` solo queda disponible cuando el iterador se
    agota; el llamador NO debe promover salida antes de verificar el commit.
    """

    def __init__(self, stream, header: HeaderV2):
        self.stream = stream
        self.header = header
        self.commit_tag: bytes = b""
        self._clen_sum = 0

    def __iter__(self):
        for expected_index in range(self.header.chunk_count):
            prefix = self.stream.read(12)
            if len(prefix) != 12:
                raise AuthenticationError()
            index, clen = struct.unpack(">QI", prefix)
            if index != expected_index or clen > self.header.chunk_size:
                raise AuthenticationError()
            sealed = self.stream.read(clen + settings.TAG_LEN)
            if len(sealed) != clen + settings.TAG_LEN:
                raise AuthenticationError()
            self._clen_sum += clen
            yield index, clen, sealed
        # Exactamente la etiqueta de commit y NADA después: un byte añadido es
        # manipulación (RF-36). Leer en dos pasos evita asignar un tail gigante.
        tail = self.stream.read(settings.TAG_LEN)
        if len(tail) != settings.TAG_LEN or self.stream.read(1):
            raise AuthenticationError()
        if self._clen_sum != self.header.plaintext_len:
            raise AuthenticationError()
        self.commit_tag = tail

