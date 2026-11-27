"""Streaming autenticado v1.1 — coordinador del flujo por chunks.

BARRERA (F1-05 / dictamen V11-SEC-DESIGN-DECISION §6): ``require_approval()``
permanece intacta y se invoca PRIMERO en ``encrypt_stream``, ``decrypt_stream``
y en las variantes de archivo. ``settings.STREAMING_APPROVED`` sigue siendo
``False`` en el producto; solo las pruebas la conmutan en memoria.
La CLI y los servicios NUNCA la activan.

Formato congelado (SF-1..SF-5):
  nonce_i = R(32 b) || uint64_be(contador GLOBAL monótono por clave + i)
  AAD_i   = "BVCHNK01" || H_stream || uint64_be(i) || uint32_be(clen_i)
  M_commit= "BVCMIT01" || H_stream || uint64_be(N) || tag_N-1
  K_commit= HKDF-Expand(clave maestra, "BLACKVAULT/COMMIT/v1"||key_id||H_stream, 32)

H-2: el motor consume un ITERADOR de plaintext y escribe en un SUMIDERO
incremental; no existen listas de todos los chunks, todos los registros ni
todos los plaintexts. Las variantes ``*_to_file`` hacen E/S real por chunk:
cifrado directo al destino y descifrado a un temporal atómico que solo se
promueve después de verificar TODAS las etiquetas y el commit.

H-3: el contador del nonce está cubierto por el AAD (H_stream), por lo que en
descifrado NO se clasifica como "formato/cota": cualquier manipulación converge
en el mensaje uniforme de autenticidad. ``UnsupportedFormatError`` queda
reservado a campos estructurales/de cota NO cubiertos por el AAD.
"""
import io
import struct
from pathlib import Path

from ..config import settings
from ..errors.exceptions import (
    AuthenticationError,
    InvalidFormatError,
    StreamingNotApprovedError,
    UnsupportedFormatError,
)
from ..files.safe_write import AtomicWriter
from ..integrity import format as fmt
from . import aead, kdf, nonce as nonce_mod


def require_approval() -> None:
    if not settings.STREAMING_APPROVED:
        raise StreamingNotApprovedError()


def _materialize_chunks(plaintext, chunk_size: int) -> tuple[list[bytes], int]:
    """Acota antiderivación: valida cotas ANTES de cualquier bucle cifrado.

    Solo la usan las pruebas y los llamados en memoria; la ruta de archivos
    grandes entrega un iterador directamente a :func:`_encrypt_into`.
    """
    chunks: list[bytes] = []
    total = 0
    if isinstance(plaintext, (bytes, bytearray)):
        data = bytes(plaintext)
        pieces = [data[i:i + chunk_size] for i in range(0, len(data), chunk_size)] or [b""]
    else:
        try:
            pieces = list(plaintext)
        except TypeError as exc:
            raise UnsupportedFormatError() from exc
        if not pieces:
            pieces = [b""]
    for piece in pieces:
        if not isinstance(piece, (bytes, bytearray)):
            raise UnsupportedFormatError()
        size = len(piece)
        # Cuerpo vacío: N=1 y clen_0=0 es VÁLIDO y debe verificar tag (RF-35).
        if size == 0 and len(pieces) != 1:
            raise UnsupportedFormatError()
        if size > chunk_size:
            raise UnsupportedFormatError()
        total += len(piece)
        if total > settings.STREAM_MAX_FILE_SIZE or len(chunks) >= settings.MAX_CHUNK_COUNT:
            raise UnsupportedFormatError()
        chunks.append(bytes(piece))
    return chunks, total


def _check_encrypt_args(key, key_id, kind: int, chunk_size: int, entry_count: int) -> None:
    if (
        not isinstance(key, (bytes, bytearray)) or len(key) != settings.KEY_LEN
        or not isinstance(key_id, (bytes, bytearray)) or len(key_id) != settings.KEY_ID_LEN
        or kind not in (settings.KIND_FILE, settings.KIND_FOLDER)
        or not isinstance(chunk_size, int)
        or not 1 <= chunk_size <= settings.MAX_CHUNK_SIZE
        or not 0 <= entry_count <= settings.MAX_ENTRIES
        or (kind == settings.KIND_FILE and entry_count != 0)
    ):
        raise UnsupportedFormatError()


def _encrypt_into(key, key_id, chunks, total: int, count: int, *, kind: int,
                  chunk_size: int, entry_count: int, allocator=None, sink) -> None:
    """Motor común: escribe cabecera, registros y commit a ``sink`` (callable)."""
    if (
        not isinstance(total, int) or not 0 <= total <= settings.STREAM_MAX_FILE_SIZE
        or not isinstance(count, int) or not 1 <= count <= settings.MAX_CHUNK_COUNT
    ):
        raise UnsupportedFormatError()

    # Reserva atómica de N nonce + 1 para el commit (contabilizado). K_commit es
    # clave derivada con dominio separado: su única invocación se cubre con esa
    # misma reserva atómica y queda documentada aquí (SF-2 / §2.2 del dictamen).
    reserved = allocator if allocator is not None else nonce_mod.NonceAllocator()
    prefix, start = reserved.reserve(key_id, count + 1)
    header = fmt.build_header_v2(
        key_id, nonce_mod.build_nonce(prefix, start), total, chunk_size, count,
        entry_count=entry_count, kind=kind,
    )
    sink(header.raw)

    seen = 0
    running = 0
    last_tag = b""
    for index, chunk in enumerate(chunks):
        if not isinstance(chunk, (bytes, bytearray)):
            raise UnsupportedFormatError()
        piece = bytes(chunk)
        size = len(piece)
        if size > chunk_size or (size == 0 and count != 1):
            raise UnsupportedFormatError()
        seen += 1
        running += size
        if seen > count or running > total or running > settings.STREAM_MAX_FILE_SIZE:
            raise UnsupportedFormatError()
        nonce_i = nonce_mod.build_nonce(prefix, start + index)
        aad_i = (
            fmt.AAD_CHUNK_DOMAIN + header.raw
            + struct.pack(">Q", index) + struct.pack(">I", size)
        )
        sealed = aead.encrypt(key, nonce_i, piece, aad_i)
        last_tag = sealed[-settings.TAG_LEN:]
        sink(struct.pack(">QI", index, size))
        sink(sealed)
    if seen != count or running != total:
        raise UnsupportedFormatError()

    commit_key = kdf.derive_commit_key(bytes(key), bytes(key_id), header.raw)
    m_commit = (
        fmt.COMMIT_DOMAIN + header.raw + struct.pack(">Q", count) + last_tag
    )
    commit_tag = aead.encrypt(
        commit_key, nonce_mod.build_nonce(prefix, start + count), b"", m_commit,
    )
    sink(commit_tag)


def encrypt_stream(
    key=None,
    key_id=None,
    plaintext=b"",
    *,
    kind: int = settings.KIND_FILE,
    chunk_size: int = settings.DEFAULT_CHUNK_SIZE,
    entry_count: int = 0,
    allocator=None,
) -> bytes:
    """Devuelve ``cabecera v2 || registros de chunks || etiqueta de commit``."""
    require_approval()  # barrera: se ejecuta SIEMPRE antes que cualquier lógica
    _check_encrypt_args(key, key_id, kind, chunk_size, entry_count)
    chunks, total = _materialize_chunks(plaintext, chunk_size)
    count = len(chunks)  # N >= 1 incluso con cuerpo vacío (F-07)
    buffer = io.BytesIO()
    _encrypt_into(
        key, key_id, chunks, total, count, kind=kind, chunk_size=chunk_size,
        entry_count=entry_count, allocator=allocator, sink=buffer.write,
    )
    return buffer.getvalue()


def encrypt_stream_to_file(
    key, key_id, chunks, destination, *, total: int, count: int,
    kind: int = settings.KIND_FILE, chunk_size: int = settings.DEFAULT_CHUNK_SIZE,
    entry_count: int = 0, allocator=None, overwrite: bool = False,
) -> Path:
    """Cifra un ITERADOR de chunks directamente a disco (H-2).

    ``total`` y ``count`` se calculan en una primera pasada de metadatos, sin
    retener contenido. El temporal atómico se limpia si cualquier chunk falla.
    """
    require_approval()  # barrera intacta también en la variante de archivo
    _check_encrypt_args(key, key_id, kind, chunk_size, entry_count)
    target = Path(destination).expanduser()
    with AtomicWriter(target, overwrite=overwrite) as writer:
        _encrypt_into(
            key, key_id, chunks, total, count, kind=kind, chunk_size=chunk_size,
            entry_count=entry_count, allocator=allocator, sink=writer.write,
        )
        writer.commit()
    return target


def _open_chunk(key, header, prefix, start, index: int, clen: int, sealed: bytes) -> bytes:
    try:
        nonce_i = nonce_mod.build_nonce(prefix, start + index)
    except InvalidFormatError as exc:
        # H-3: un contador no representable es un campo cubierto por AAD;
        # nunca se clasifica como formato/cota. Mensaje uniforme.
        raise AuthenticationError() from exc
    aad_i = (
        fmt.AAD_CHUNK_DOMAIN + header.raw
        + struct.pack(">Q", index) + struct.pack(">I", clen)
    )
    return aead.decrypt(key, nonce_i, sealed, aad_i)


def _verify_commit(key, key_id, header, prefix, start, commit_tag: bytes, last_tag: bytes) -> None:
    commit_key = kdf.derive_commit_key(bytes(key), bytes(key_id), header.raw)
    m_commit = (
        fmt.COMMIT_DOMAIN + header.raw
        + struct.pack(">Q", header.chunk_count) + last_tag
    )
    try:
        nonce_c = nonce_mod.build_nonce(prefix, start + header.chunk_count)
    except InvalidFormatError as exc:
        raise AuthenticationError() from exc
    aead.decrypt(commit_key, nonce_c, commit_tag, m_commit)


def _authenticate_stream(key, key_id, reader, sink=None) -> fmt.HeaderV2:
    """Verifica TODOS los tags y el commit; ``sink`` recibe cada plaintext.

    El commit se comprueba DESPUÉS de agotar los registros. Si ``sink`` escribe
    en un temporal, el llamador solo debe promoverlo cuando esta función
    retorne sin excepción. Sin retorno anticipado en archivo vacío (RF-35).
    """
    header_bytes = reader.read(fmt.HEADER_LEN_V2)
    header = fmt.parse_header_v2(header_bytes)
    if header.key_id != bytes(key_id):
        raise AuthenticationError()
    prefix, start = nonce_mod.split_nonce(header.nonce)
    # H-3: NO hay comprobación temprana de `start + chunk_count` contra el
    # presupuesto: el contador forma parte del AAD (header.raw). Un valor
    # manipulado debe fallar en la etiqueta con el mensaje uniforme.
    body = fmt.StreamBodyReader(reader, header)
    last_tag = b""
    for index, clen, sealed in body:
        plaintext = _open_chunk(key, header, prefix, start, index, clen, sealed)
        last_tag = sealed[-settings.TAG_LEN:]
        if sink is not None:
            sink(plaintext)
    _verify_commit(key, key_id, header, prefix, start, body.commit_tag, last_tag)
    return header


def decrypt_stream(
    key=None,
    key_id=None,
    blob=b"",
    *,
    allocator=None,
) -> bytes:
    """Verifica TODOS los tags y el commit; solo entonces entrega plaintext."""
    require_approval()  # barrera: se ejecuta SIEMPRE antes que cualquier lógica
    if (
        not isinstance(key, (bytes, bytearray)) or len(key) != settings.KEY_LEN
        or not isinstance(key_id, (bytes, bytearray)) or len(key_id) != settings.KEY_ID_LEN
        or not isinstance(blob, (bytes, bytearray))
    ):
        raise UnsupportedFormatError()
    pieces: list[bytes] = []
    _authenticate_stream(key, key_id, io.BytesIO(bytes(blob)), sink=pieces.append)
    return b"".join(pieces)


def decrypt_stream_to_file(key, key_id, source, destination, *, overwrite: bool = False) -> Path:
    """Descifra por chunks a un temporal y promueve SOLO tras verificar todo.

    H-2: cada chunk autenticado se escribe inmediatamente; un fallo en cualquier
    etiqueta o en el commit elimina el temporal atómico sin salida parcial.
    """
    require_approval()  # barrera intacta también en la variante de archivo
    if (
        not isinstance(key, (bytes, bytearray)) or len(key) != settings.KEY_LEN
        or not isinstance(key_id, (bytes, bytearray)) or len(key_id) != settings.KEY_ID_LEN
    ):
        raise UnsupportedFormatError()
    target = Path(destination).expanduser()
    with open(Path(source).expanduser(), "rb") as reader:
        with AtomicWriter(target, overwrite=overwrite) as writer:
            _authenticate_stream(key, key_id, reader, sink=writer.write)
            writer.commit()
    return target


def authenticate_stream_bytes(key, key_id, blob) -> fmt.HeaderV2:
    """Verificación [06] en memoria (compatibilidad v1.1), sin entregar salida.

    NO invoca ``require_approval``: verificar un contenedor existente es una
    operación de solo lectura, no una activación del modo streaming de producto.
    La barrera sigue intacta en las cuatro funciones de cifrado/descifrado.
    """
    if (
        not isinstance(key, (bytes, bytearray)) or len(key) != settings.KEY_LEN
        or not isinstance(key_id, (bytes, bytearray)) or len(key_id) != settings.KEY_ID_LEN
        or not isinstance(blob, (bytes, bytearray))
    ):
        raise UnsupportedFormatError()
    return _authenticate_stream(key, key_id, io.BytesIO(bytes(blob)), sink=None)


def authenticate_stream_file(key, key_id, path) -> fmt.HeaderV2:
    """Envoltorio DELGADO de ``_authenticate_stream`` para archivos (v1.2 C-5).

    Única implementación de autenticidad: lee el contenedor por chunks con
    ``StreamBodyReader`` y ``sink=None``, sin materializarlo en RAM, sin
    entregar contenido y sin invocar ``require_approval()`` (solo lectura).
    """
    if (
        not isinstance(key, (bytes, bytearray)) or len(key) != settings.KEY_LEN
        or not isinstance(key_id, (bytes, bytearray)) or len(key_id) != settings.KEY_ID_LEN
    ):
        raise UnsupportedFormatError()
    with open(Path(path).expanduser(), "rb") as reader:
        return _authenticate_stream(key, key_id, reader, sink=None)
