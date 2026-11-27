"""Guarda de espacio COMPARTIDA de v1.2 (C-2/C-3/C-6).

``ensure_free_space`` es la ÚNICA implementación de la comprobación de espacio
libre; la invocan ``[01]``, ``[02]``, ``[10]`` y ``[11]`` antes de crear
cualquier archivo temporal. Falla cerrado: si ``shutil.disk_usage`` no puede
determinar el espacio, se emite ``InsufficientSpaceError`` sin cifras
inventadas. Nunca se omite el margen fijo de 64 MiB.

El factor configurable ``BLACKVAULT_SPACE_FACTOR`` (default 2.0, mínimo 1.0)
se valida aquí ANTES de cualquier lectura o temporal. Un factor menor al
mínimo reduce el margen y aumenta el riesgo de fallo a mitad de operación;
ni siquiera con 1.0 se elude la física del disco.
"""
import math
import shutil
from pathlib import Path

from ..config import settings
from ..errors.exceptions import InvalidSpaceFactorError, InsufficientSpaceError


def validate_space_factor(factor=None) -> float:
    """Devuelve el factor operativo o lo rechaza antes de cualquier E/S.

    ``factor=None`` lee la configuración; un factor explícito sirve para
    pruebas controladas. No se aceptan NaN, infinitos ni valores < 1.0.
    """
    if factor is None:
        try:
            value = settings.get_space_factor()
        except (TypeError, ValueError) as exc:
            raise InvalidSpaceFactorError(
                "Factor de espacio inválido: no se pudo interpretar "
                "BLACKVAULT_SPACE_FACTOR como número. Se requiere un valor >= 1.0. "
                "Reducir el margen aumenta el riesgo de fallo a mitad de operación. "
                "No se realizó ninguna operación."
            ) from exc
    else:
        try:
            value = float(factor)
        except (TypeError, ValueError) as exc:
            raise InvalidSpaceFactorError() from exc
    if not math.isfinite(value) or value < settings.SPACE_FACTOR_MIN:
        raise InvalidSpaceFactorError(
            f"Factor de espacio inválido: F={value}; se requiere un valor >= "
            f"{settings.SPACE_FACTOR_MIN:.1f}. Reducir el margen aumenta el riesgo "
            "de fallo a mitad de operación. No se realizó ninguna operación."
        )
    return value


def ensure_free_space(destination, estimated: int, factor=None) -> int:
    """Comprueba ``free >= F * estimated + 64 MiB`` y devuelve lo requerido.

    Se llama antes de ``AtomicWriter.__enter__`` y antes de cualquier
    ``mkstemp``. Los textos son los fijados por Seguridad (V12-SEC-DESIGN §3.2):
    uno con cifras para insuficiencia y otro sin cifras para ``OSError``.
    Solo se exponen cifras de espacio, el volumen y el factor público.
    """
    current = validate_space_factor(factor)
    if not isinstance(estimated, int) or isinstance(estimated, bool) or estimated < 0:
        raise ValueError("estimated debe ser un número entero de bytes >= 0")
    required = int(math.ceil(current * estimated)) + settings.SPACE_MARGIN_BYTES
    volume = str(Path(destination).expanduser().parent)

    try:
        available = shutil.disk_usage(volume).free
    except OSError as exc:
        raise InsufficientSpaceError(
            f"Espacio insuficiente: no se pudo determinar el espacio libre en "
            f"{volume} (factor actual F={current}). "
            "No se realizó ninguna operación."
        ) from exc

    if available < required:
        raise InsufficientSpaceError(
            f"Espacio insuficiente: se requieren {required} bytes "
            f"(≈{required / 2 ** 30:.2f} GiB, factor actual F={current}), "
            f"hay {available} bytes libres (≈{available / 2 ** 30:.2f} GiB) "
            f"en {volume}. Libere al menos {required - available} bytes o elija "
            "otro destino. No se realizó ninguna operación."
        )
    return required
