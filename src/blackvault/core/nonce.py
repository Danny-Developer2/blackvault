"""Nonce NIST SP 800-38D §8.2.1: prefijo aleatorio de 32 bits + contador global.

SF-1 / RF-31 (dictamen V11-SEC-DESIGN-DECISION §2.1): el contador de 64 bits es
GLOBAL y MONOTONO POR CLAVE, nunca se reinicia por operación. ``R`` es solo
defensa en profundidad. Quedan prohibidas la opción 64+64 (IV de 16 bytes) y la
forma ``base XOR (0||i)``.

SF-2 / F-04: presupuesto efectivo de 2^32 invocaciones por clave; rotación
anticipada con margen; reserva atómica y crash-safe con ``fsync``. Si el
proceso muere tras reservar, el rango quema y nunca se reutiliza (dirección
segura del fallo). Dos reservadores concurrentes se serializan o fallan rápido.
"""
import hashlib
import os
import struct
import tempfile
from pathlib import Path

from ..config import settings
from ..errors.exceptions import (
    InvalidFormatError,
    NonceBudgetExhaustedError,
    NonceReservationError,
)

try:  # macOS / Linux
    import fcntl
except ImportError:  # pragma: no cover - Windows usa O_EXCL sobre el lock
    fcntl = None


def _fsync_dir(path: Path) -> None:
    """Persiste la creación del archivo de estado en el directorio."""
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


def new_nonce() -> bytes:
    """Nonce aleatorio de 96 bits para v1 (operación única)."""
    return os.urandom(settings.NONCE_LEN)


def new_key_id() -> bytes:
    return os.urandom(settings.KEY_ID_LEN)


def new_key() -> bytes:
    return os.urandom(settings.KEY_LEN)


def random_prefix() -> bytes:
    """R: 32 bits aleatorios del SO (defensa en profundidad)."""
    return os.urandom(settings.NONCE_PREFIX_LEN)


def build_nonce(prefix: bytes, counter: int) -> bytes:
    """IV de 12 bytes = prefijo de 32 bits || uint64_be(contador global)."""
    if (
        not isinstance(prefix, (bytes, bytearray))
        or len(prefix) != settings.NONCE_PREFIX_LEN
        or not isinstance(counter, int)
        or not 0 <= counter < 2 ** 64
    ):
        raise InvalidFormatError()
    return bytes(prefix) + struct.pack(">Q", counter)


def split_nonce(nonce: bytes) -> tuple[bytes, int]:
    """Parte inversa de :func:`build_nonce` (cabecera v2 leída byte a byte)."""
    if not isinstance(nonce, (bytes, bytearray)) or len(nonce) != settings.NONCE_LEN:
        raise InvalidFormatError()
    prefix = bytes(nonce[: settings.NONCE_PREFIX_LEN])
    counter = struct.unpack(">Q", bytes(nonce[settings.NONCE_PREFIX_LEN :]))[0]
    return prefix, counter


class NonceAllocator:
    """Reserva atómica de rangos de contador global por clave.

    El archivo de estado guarda el SIGUIENTE contador libre. Se persiste con
    ``fsync`` ANTES de usar el rango: un crash tras la reserva consume el rango,
    nunca lo devuelve. El bloqueo exclusivo no bloqueante hace fallar rápido a
    un segundo reservador.
    """

    def __init__(self, state_dir=None, budget=None, margin=None):
        self.state_dir = (
            Path(state_dir).expanduser()
            if state_dir is not None
            else settings.get_nonce_state_dir()
        )
        self.budget = int(budget if budget is not None else settings.GCM_INVOCATION_BUDGET)
        if self.budget < 1:
            raise NonceBudgetExhaustedError()
        # Rotación anticipada con margen. Para presupuestos pequeños de prueba
        # el margen se acota para no invalidar toda la batería.
        self.margin = int(margin) if margin is not None else min(2 ** 16, self.budget // 4)
        if self.margin < 0 or self.margin >= self.budget:
            raise NonceBudgetExhaustedError()

    def _paths(self, key_id: bytes) -> tuple[Path, Path]:
        if not isinstance(key_id, (bytes, bytearray)) or len(key_id) != settings.KEY_ID_LEN:
            raise InvalidFormatError()
        # key_id es contexto público; se hashea para no exponerlo en nombres de archivo.
        token = hashlib.sha256(bytes(key_id)).hexdigest()[:32]
        state = self.state_dir / f"ctr-{token}.state"
        return state, state.with_suffix(".lock")

    def reserve(self, key_id: bytes, count: int) -> tuple[bytes, int]:
        """Reserva ``count`` contadores; devuelve ``(R, primer_contador)``."""
        if not isinstance(count, int) or count < 1:
            raise InvalidFormatError()
        state, lock_path = self._paths(key_id)
        self.state_dir.mkdir(parents=True, exist_ok=True)
        lock_fd = os.open(str(lock_path), os.O_CREAT | os.O_RDWR, 0o600)
        try:
            if fcntl is not None:
                try:
                    fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except (BlockingIOError, OSError) as exc:
                    raise NonceReservationError() from exc
            else:  # pragma: no cover - Windows: fail-fast por O_EXCL
                try:
                    os.close(os.open(str(lock_path) + ".win", os.O_CREAT | os.O_EXCL, 0o600))
                except FileExistsError as exc:
                    raise NonceReservationError() from exc

            current = 0
            if state.exists():
                try:
                    current = int(state.read_text(encoding="ascii").strip())
                except (OSError, ValueError) as exc:
                    raise NonceReservationError() from exc
                if current < 0 or current > self.budget:
                    raise NonceBudgetExhaustedError()

            limit = self.budget - self.margin
            if current + count > limit:
                # Rotación ANTES del límite: nunca se entrega un rango que
                # cruza el presupuesto efectivo de la clave.
                raise NonceBudgetExhaustedError()

            # Persistir el nuevo valor ANTES de emitir ningún nonce: si el
            # proceso muere aquí, el rango queda quemado y no se reutiliza.
            # H-7: escritura atómica (temporal mismo directorio + fsync +
            # os.replace + fsync de directorio) para eliminar la ventana de
            # truncado no atómico del O_TRUNC original.
            fd, tmp_name = tempfile.mkstemp(
                prefix=".ctr-state-", suffix=".tmp", dir=str(self.state_dir)
            )
            try:
                os.fchmod(fd, 0o600)
                with os.fdopen(fd, "w", encoding="ascii") as handle:
                    handle.write(str(current + count))
                    handle.flush()
                    os.fsync(handle.fileno())
                os.replace(tmp_name, state)
            except BaseException:
                try:
                    os.unlink(tmp_name)
                except OSError:
                    pass
                raise
            _fsync_dir(self.state_dir)
            return random_prefix(), current
        finally:
            if fcntl is not None:
                try:
                    fcntl.flock(lock_fd, fcntl.LOCK_UN)
                except OSError:
                    pass
            os.close(lock_fd)

    def peek(self, key_id: bytes) -> int:
        """Solo lectura: siguiente contador libre (para verificación en pruebas)."""
        state, _ = self._paths(key_id)
        if not state.exists():
            return 0
        try:
            return int(state.read_text(encoding="ascii").strip())
        except (OSError, ValueError) as exc:
            raise NonceReservationError() from exc
