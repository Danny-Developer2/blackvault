"""Orquestación de carpetas [10]/[11] (v1.1, contenedor B1).

El hook determinista de prueba se inyecta AQUÍ (P-30/P-38), nunca en ``core/``.

H-4: la aprobación se comprueba en la FRONTERA del servicio, ANTES de
``walk_folder`` y antes de leer o hashear cualquier fuente. Con la barrera
desactivada no se hace E/S del árbol.

H-2: ni cifrado ni descifrado materializan el volumen. El manifiesto se
serializa entrada a entrada; el contenido se entrega como un flujo de chunks;
el descifrado escribe cada chunk verificado a un archivo temporal atómico y
solo promueve tras verificar todas las etiquetas y el commit.
"""
import hashlib
import os
import struct
import tempfile
from pathlib import Path

from .. import core
from ..config import settings
from ..errors.exceptions import (
    AuthenticationError,
    InvalidPathError,
    StreamingNotApprovedError,
    UnsupportedFormatError,
)
from ..files.paths import (
    output_path_for_folder_decrypt,
    output_path_for_folder_encrypt,
    safe_resolve_under,
    validate_input_file,
)
from ..files.space import ensure_free_space, validate_space_factor
from ..files.tree_write import AtomicTreeWriter
from ..files.walk import iter_source_chunks, walk_folder
from ..integrity import format as fmt
from ..integrity import manifest as manifest_mod  # noqa: F401
from ..integrity.manifest import (
    ENTRY_DIR,
    ENTRY_FILE,
    ManifestEntry,
    iter_manifest,
    parse_manifest,
)
from ..logging.secure_logger import log_event


def _require_approval() -> None:
    """H-4: barrera en la frontera, sin invocar ``core/`` ni tocar fuentes."""
    if not settings.STREAMING_APPROVED:
        raise StreamingNotApprovedError()


def _iter_aligned_chunks(parts, chunk_size: int):
    """Compone piezas heterogéneas en chunks alineados de ``chunk_size``."""
    buffer = bytearray()
    for part in parts:
        buffer += part
        while len(buffer) >= chunk_size:
            yield bytes(buffer[:chunk_size])
            del buffer[:chunk_size]
    if buffer:
        yield bytes(buffer)


def _iter_container_size(container: Path) -> int:
    """Tamaño del payload (solo estructura) para reservar espacio ANTES del temporal."""
    with open(container, "rb") as handle:
        header = fmt.parse_header_v2(handle.read(fmt.HEADER_LEN_V2))
    return header.plaintext_len


def _iter_verified_file_chunks(handle, content_len: int, digest, chunk_size: int):
    """Entrega chunks de un archivo del payload actualizando su hash (H-2)."""
    remaining = content_len
    while remaining > 0:
        piece = handle.read(min(chunk_size, remaining))
        if not piece:
            raise AuthenticationError()
        remaining -= len(piece)
        digest.update(piece)
        yield piece
    if remaining != 0:
        raise AuthenticationError()


class FolderService:
    def encrypt_folder(self, source, key, destination=None, *, overwrite=False,
                       hook=None, allocator=None, chunk_size=None) -> Path:
        _require_approval()  # H-4: ANTES de walk_folder y de cualquier lectura
        validate_space_factor()  # C-6: rechazo del factor ANTES de leer/hashear
        root = Path(source).expanduser()
        if not root.is_dir():
            raise InvalidPathError()
        root = root.resolve()
        entries = walk_folder(root)
        if hook is not None:
            hook("enumerate_done", entries)  # disparador determinista (P-30)
        chunk_size = int(chunk_size) if chunk_size is not None else settings.DEFAULT_CHUNK_SIZE
        if not 1 <= chunk_size <= settings.MAX_CHUNK_SIZE:
            raise UnsupportedFormatError()

        # 1ª pasada: SOLO metadatos y hashes, sin retener contenido.
        manifest_entries: list[ManifestEntry] = []
        for entry in entries:
            if entry.is_dir:
                manifest_entries.append(ManifestEntry(ENTRY_DIR, entry.rel_path))
                continue
            digest = hashlib.sha256()
            for piece in iter_source_chunks(entry, chunk_size, hook=hook):
                digest.update(piece)
            manifest_entries.append(ManifestEntry(
                ENTRY_FILE, entry.rel_path, entry.size, digest.digest(),
            ))

        manifest_len = sum(len(part) for part in iter_manifest(manifest_entries))
        estimated = sum(entry.size for entry in entries if not entry.is_dir)
        total = 8 + manifest_len + estimated  # prefijo >Q del manifiesto
        count = max(1, (total + chunk_size - 1) // chunk_size)
        dest = (Path(destination).expanduser() if destination is not None
                else output_path_for_folder_encrypt(root))
        ensure_free_space(dest, estimated)

        def payload_parts():
            yield struct.pack(">Q", manifest_len)
            yield from iter_manifest(manifest_entries)
            for entry in entries:
                if not entry.is_dir:
                    yield from iter_source_chunks(entry, chunk_size, hook=hook)

        # 2ª pasada: el flujo de chunks se cifra directamente al destino.
        core.streaming.encrypt_stream_to_file(
            key.key, key.key_id, _iter_aligned_chunks(payload_parts(), chunk_size), dest,
            total=total, count=count, kind=settings.KIND_FOLDER,
            chunk_size=chunk_size, entry_count=len(manifest_entries),
            allocator=allocator, overwrite=overwrite,
        )
        log_event("encrypt_ok", path=str(root), destination=str(dest),
                  count=len(manifest_entries), size=estimated, version=2)
        return dest

    def decrypt_folder(self, source, key, destination=None, *, replace=False,
                       hook=None, chunk_size=None) -> Path:
        _require_approval()  # H-4: ANTES de leer el contenedor
        validate_space_factor()  # C-6: rechazo del factor ANTES de leer la cabecera
        container = validate_input_file(source)
        dest = (Path(destination).expanduser() if destination is not None
                else output_path_for_folder_decrypt(container))
        chunk_size = int(chunk_size) if chunk_size is not None else settings.DEFAULT_CHUNK_SIZE
        if not 1 <= chunk_size <= settings.MAX_CHUNK_SIZE:
            raise UnsupportedFormatError()
        expected_payload = _iter_container_size(container)
        ensure_free_space(dest, expected_payload)

        dest.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(
            prefix=".bvault-plain-", suffix=".part", dir=str(dest.parent)
        )
        os.close(fd)
        plaintext = Path(tmp_name)
        try:
            # Descifrado incremental a temporal: cada chunk verificado se
            # escribe al instante; solo se promueve tras validar el commit.
            core.streaming.decrypt_stream_to_file(
                key.key, key.key_id, container, plaintext, overwrite=True,
            )
            with open(plaintext, "rb") as handle:
                prefix = handle.read(8)
                if len(prefix) != 8:
                    raise AuthenticationError()
                manifest_len = struct.unpack(">Q", prefix)[0]
                if manifest_len > settings.STREAM_MAX_FILE_SIZE:
                    raise UnsupportedFormatError()
                manifest_bytes = handle.read(manifest_len)
                if len(manifest_bytes) != manifest_len:
                    raise AuthenticationError()
                entries = parse_manifest(manifest_bytes)

                # Re-validación de rutas contra el destino AUNQUE el manifiesto
                # esté autenticado: un atacante con la clave podría fabricar
                # rutas '../' (RF-30).
                for entry in entries:
                    safe_resolve_under(dest, entry.path)
                expected_contents = sum(
                    entry.content_len for entry in entries
                    if entry.entry_type == ENTRY_FILE
                )

                with AtomicTreeWriter(dest, replace=replace) as writer:
                    offset = 0
                    for entry in entries:
                        if hook is not None:
                            hook("pre_write", entry)  # P-38: crash durante promoción
                        if entry.entry_type == ENTRY_DIR:
                            writer.ensure_dir(entry.path)
                            continue
                        digest = hashlib.sha256()
                        written = writer.write_file_stream(
                            entry.path,
                            _iter_verified_file_chunks(
                                handle, entry.content_len, digest, chunk_size,
                            ),
                        )
                        if (written != entry.content_len
                                or digest.digest() != entry.content_sha256):
                            raise AuthenticationError()
                        offset += entry.content_len
                    if handle.read(1) or offset != expected_contents:
                        raise AuthenticationError()
                    writer.commit()
            log_event("decrypt_ok", path=str(container), destination=str(dest),
                      count=len(entries), size=offset, version=2)
        finally:
            try:
                plaintext.unlink()
            except OSError:
                pass
        return dest
