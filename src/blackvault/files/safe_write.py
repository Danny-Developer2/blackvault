"""Temporal en el mismo directorio + renombrado atómico (RNF-05/RNF-06).

El modo se aplica al descriptor ANTES de escribir: no existe ventana en la
que el archivo sea legible por otros usuarios. Un fallo de chmod aborta la
operación y elimina el temporal.
"""
import os
import tempfile
from pathlib import Path

from ..errors.exceptions import OverwriteError


class AtomicWriter:
    """Context manager: si no se hace commit, el temporal se elimina siempre."""

    def __init__(self, destination, overwrite: bool = False, mode: int = 0o600):
        self.destination = Path(destination).expanduser()
        self.overwrite = overwrite
        self.mode = mode
        self.temp_path: Path | None = None
        self._fh = None
        self.committed = False

    def __enter__(self) -> "AtomicWriter":
        parent = self.destination.parent
        parent.mkdir(parents=True, exist_ok=True)
        if self.destination.exists() and not self.overwrite:
            raise OverwriteError()
        fd, name = tempfile.mkstemp(prefix=".blackvault-tmp-", suffix=".part", dir=str(parent))
        self.temp_path = Path(name)
        try:
            if hasattr(os, "fchmod"):
                os.fchmod(fd, self.mode)
            else:  # Windows: mejor esfuerzo; la limitación de ACL está documentada.
                os.chmod(name, self.mode)
        except OSError:
            os.close(fd)
            try:
                Path(name).unlink()
            except OSError:
                pass
            self.temp_path = None
            raise
        self._fh = os.fdopen(fd, "wb")
        return self

    def write(self, data: bytes) -> None:
        if self._fh is None:
            raise RuntimeError("Escritor atómico no inicializado.")
        self._fh.write(data)

    def commit(self) -> Path:
        if self._fh is None:
            raise RuntimeError("Escritor atómico no inicializado.")
        self._fh.flush()
        os.fsync(self._fh.fileno())
        self._fh.close()
        self._fh = None
        if self.destination.exists() and not self.overwrite:
            self._cleanup()
            raise OverwriteError()
        os.replace(self.temp_path, self.destination)
        self.committed = True
        self.temp_path = None
        return self.destination

    def _cleanup(self) -> None:
        if self._fh is not None:
            try:
                self._fh.close()
            except OSError:
                pass
            self._fh = None
        if self.temp_path is not None:
            try:
                self.temp_path.unlink()
            except OSError:
                pass
            self.temp_path = None

    def __exit__(self, exc_type, exc, tb) -> bool:
        if not self.committed:
            self._cleanup()
        return False


def atomic_write_bytes(destination, data: bytes, overwrite: bool = False, mode: int = 0o600) -> Path:
    with AtomicWriter(destination, overwrite=overwrite, mode=mode) as writer:
        writer.write(data)
        return writer.commit()
