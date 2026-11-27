"""AtomicTreeWriter — promoción atómica de un ÁRBOL (v1.1 / CTO-4).

Separado de ``AtomicWriter`` para no convertirlo en un escritor polimórfico y
evitar regresiones en v1.0. Reutiliza sus garantías: temporal en el mismo
directorio, permisos desde creación, ``fsync`` y limpieza en fallo; añade
``fsync`` de directorio antes y después del renombrado.

La garantía fuerte solo vale con DESTINO INEXISTENTE. Si existe, se rechaza
por defecto; solo con ``replace=True`` (confirmación explícita) se sigue la
secuencia respaldo + promoción, de DOS PASOS y NO ATÓMICA ante un crash. La
ventana va desde que se mueve el destino antiguo hasta que se completa la
promoción; se documenta al operador en la CLI.
"""
import os
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from ..errors.exceptions import DestinationExistsError
from .paths import safe_resolve_under


def _fsync_dir(path: Path) -> None:
    try:
        fd = os.open(str(path), os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(fd)
    except OSError:
        pass
    finally:
        os.close(fd)


class AtomicTreeWriter:
    """Context manager: si no se hace ``commit()``, la preparación se elimina."""

    def __init__(self, destination, *, replace: bool = False, mode_file: int = 0o600,
                 mode_dir: int = 0o700):
        self.destination = Path(destination).expanduser()
        self.replace = replace
        self.mode_file = mode_file
        self.mode_dir = mode_dir
        self.stage: Path | None = None
        self.backup: Path | None = None
        self.committed = False
        self._moved_backup = False

    def __enter__(self) -> "AtomicTreeWriter":
        parent = self.destination.parent
        parent.mkdir(parents=True, exist_ok=True)
        if self.destination.exists() and not self.replace:
            raise DestinationExistsError()
        self.stage = Path(tempfile.mkdtemp(
            prefix=".blackvault-tree-", suffix=".part", dir=str(parent),
        ))
        os.chmod(self.stage, self.mode_dir)  # permisos desde creación
        _fsync_dir(parent)  # fsync ANTES del renombrado
        return self

    def ensure_dir(self, rel_path: str) -> Path:
        target = safe_resolve_under(self.stage, rel_path)
        target.mkdir(parents=True, exist_ok=True)
        os.chmod(target, self.mode_dir)
        return target

    def write_file(self, rel_path: str, data: bytes) -> Path:
        """Compatibilidad en memoria; delega en la escritura por chunks."""
        self.write_file_stream(rel_path, [data])
        return safe_resolve_under(self.stage, rel_path)

    def write_file_stream(self, rel_path: str, chunks) -> int:
        """Escribe un archivo del árbol desde un ITERADOR de chunks (H-2).

        El descriptor se crea con permisos 0600 desde el inicio y se hace
        ``fsync`` antes de cerrar. Si falla, ``__exit__`` elimina el stage.
        Devuelve el número de bytes escritos.
        """
        target = safe_resolve_under(self.stage, rel_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        os.chmod(target.parent, self.mode_dir)
        fd = os.open(str(target), os.O_WRONLY | os.O_CREAT | os.O_EXCL, self.mode_file)
        total = 0
        try:
            with os.fdopen(fd, "wb") as handle:
                for chunk in chunks:
                    handle.write(chunk)
                    total += len(chunk)
                handle.flush()
                os.fsync(handle.fileno())
        except BaseException:
            raise
        return total

    def commit(self) -> Path:
        if self.stage is None:
            raise RuntimeError("Escritor de árbol no inicializado.")
        parent = self.destination.parent
        _fsync_dir(self.stage)
        _fsync_dir(parent)
        if self.destination.exists():
            if not self.replace:
                raise DestinationExistsError()
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
            self.backup = self.destination.with_name(
                self.destination.name + ".backup-" + stamp
            )
            os.replace(self.destination, self.backup)  # ventana NO ATÓMICA
            self._moved_backup = True
            _fsync_dir(parent)
        try:
            os.replace(self.stage, self.destination)
        except OSError:
            if self._moved_backup and self.backup is not None:
                os.replace(self.backup, self.destination)  # rollback de la ventana
                self._moved_backup = False
            raise
        _fsync_dir(parent)  # fsync DESPUÉS del renombrado
        self.committed = True
        self.stage = None
        return self.destination

    def _cleanup(self) -> None:
        if self.stage is not None:
            shutil.rmtree(self.stage, ignore_errors=True)
            self.stage = None
        if self._moved_backup and self.backup is not None:
            try:
                os.replace(self.backup, self.destination)
            except OSError:
                pass
            self._moved_backup = False

    def __exit__(self, exc_type, exc, tb) -> bool:
        if not self.committed:
            self._cleanup()
        return False
