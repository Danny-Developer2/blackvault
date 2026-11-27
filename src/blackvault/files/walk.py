"""Enumeración recursiva, rutas relativas canónicas e instantánea (v1.1).

Sin criptografía. Rechaza enlaces simbólicos y tipos no regulares (v1.1-5).
La instantánea guarda ``mtime_ns`` y ``(device, inode)``; ``revalidate()`` se
llama antes (y después) de cada lectura para abortar sin salida ante borrado,
renombrado o modificación concurrente (RF-28 / CA-V11-09).
"""
import os
import stat
from dataclasses import dataclass
from pathlib import Path

from ..config import settings
from ..errors.exceptions import AuthenticationError, InvalidPathError
from .paths import canonical_rel_path


@dataclass(frozen=True)
class WalkEntry:
    rel_path: str
    abs_path: Path
    is_dir: bool
    size: int
    mtime_ns: int
    dev: int
    ino: int

    @property
    def identity(self) -> tuple:
        return (self.dev, self.ino)

    @property
    def fingerprint(self) -> tuple:
        return (self.size, self.mtime_ns, self.dev, self.ino)


def walk_folder(root) -> list[WalkEntry]:
    """Devuelve la instantánea ordenada de forma determinista por ruta UTF-8."""
    try:
        base = Path(root).expanduser().resolve(strict=True)
    except (OSError, RuntimeError) as exc:
        raise InvalidPathError() from exc
    if not base.is_dir():
        raise InvalidPathError()

    found: list[WalkEntry] = []

    def visit(directory: Path) -> None:
        with os.scandir(directory) as iterator:
            children = list(iterator)
        for child in sorted(children, key=lambda item: item.name.encode("utf-8")):
            try:
                info = os.lstat(child.path)  # NO seguir enlaces simbólicos
            except OSError as exc:
                raise AuthenticationError() from exc
            if stat.S_ISLNK(info.st_mode):
                raise AuthenticationError()  # rechazo estricto, sin seguimiento
            rel = canonical_rel_path(os.path.relpath(child.path, base).replace(os.sep, "/"))
            is_dir = stat.S_ISDIR(info.st_mode)
            if not is_dir and not stat.S_ISREG(info.st_mode):
                raise AuthenticationError()  # FIFO, socket, dispositivo, etc.
            found.append(WalkEntry(
                rel, Path(child.path), is_dir,
                0 if is_dir else info.st_size,
                info.st_mtime_ns, info.st_dev, info.st_ino,
            ))
            if is_dir:
                visit(Path(child.path))

    visit(base)
    return sorted(found, key=lambda item: item.rel_path.encode("utf-8"))


def revalidate(entry: WalkEntry) -> None:
    """Cualquier diferencia respecto de la instantánea aborta sin salida."""
    try:
        info = os.lstat(entry.abs_path)
    except OSError as exc:
        raise AuthenticationError() from exc
    if stat.S_ISLNK(info.st_mode) or not (
        stat.S_ISDIR(info.st_mode) if entry.is_dir else stat.S_ISREG(info.st_mode)
    ):
        raise AuthenticationError()
    if (info.st_dev, info.st_ino) != entry.identity:
        raise AuthenticationError()
    # En directorios no se compara mtime/size: los archivos añadidos después de
    # enumerar se excluyen con advertencia (decisión v1.1-6), no abortan.
    if not entry.is_dir and (info.st_size, info.st_mtime_ns) != (
        entry.size, entry.mtime_ns
    ):
        raise AuthenticationError()


def iter_source_chunks(entry: WalkEntry, chunk_size: int, hook=None):
    """Lee un archivo de la instantánea en chunks, sin acumular contenido.

    H-2: mantiene la instantánea (re-stat antes y después) y el hook
    determinista (P-30), pero entrega el contenido como flujo de chunks.
    """
    if hook is not None:
        hook("pre_read", entry)  # hook determinista inyectado por folder_service
    revalidate(entry)
    remaining = entry.size
    try:
        with entry.abs_path.open("rb") as handle:
            while remaining > 0:
                piece = handle.read(min(chunk_size, remaining))
                if not piece:
                    raise AuthenticationError()
                remaining -= len(piece)
                yield piece
    except OSError as exc:
        raise AuthenticationError() from exc
    revalidate(entry)
    if remaining != 0:
        raise AuthenticationError()


def read_source(entry: WalkEntry, hook=None) -> bytes:
    """Compatibilidad en memoria; la ruta de streaming usa ``iter_source_chunks``."""
    return b"".join(iter_source_chunks(entry, settings.DEFAULT_CHUNK_SIZE, hook=hook))


def read_source_chunks(entry: WalkEntry, chunk_size: int, hook=None):
    """Alias explícito usado por el servicio de carpetas."""
    return iter_source_chunks(entry, chunk_size, hook=hook)
