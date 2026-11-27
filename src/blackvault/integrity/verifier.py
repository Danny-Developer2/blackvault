"""Verificación independiente: NO entrega contenido descifrado (RF-13).

v1.1: analizador SEPARADO para v2. Un `.enc` v1 se lee con el analizador v1
sin conversión; un `.bvault` se reconoce por versión 0x0002 y se valida
estructuralmente sin activar criptografía ni entregar contenido.
"""
from dataclasses import dataclass

from .. import core
from ..config import settings
from ..errors.exceptions import AuthenticationError
from .format import HEADER_LEN_V2, Header, HeaderV2, parse_header_v2, parse_stream_body, split_file


@dataclass(frozen=True)
class VerificationResult:
    valid: bool
    header: Header
    message: str


def verify(data: bytes, key: bytes, key_id: bytes) -> VerificationResult:
    header, body = split_file(data)
    if header.key_id != key_id:
        raise AuthenticationError()
    core.aead.decrypt(key, header.nonce, body, header.raw)  # tag validado; plaintext descartado
    return VerificationResult(True, header, "Integridad y autenticidad verificadas.")


@dataclass(frozen=True)
class VerificationResultV2:
    valid: bool
    header: HeaderV2
    message: str


def verify_v2(data: bytes, key: bytes, key_id: bytes) -> VerificationResultV2:
    """H-1: autenticación COMPLETA con la misma lógica que el descifrado.

    Ejecuta ``core.streaming.authenticate_stream_bytes`` (que verifica todas
    las etiquetas GCM y el ``commit_tag``) y descarta el plaintext. Devuelve
    ``valid=True`` solo tras esa verificación. Es operación de solo lectura:
    no activa la barrera ``require_approval()`` del modo streaming de producto.
    """
    header = core.streaming.authenticate_stream_bytes(key, key_id, data)
    return VerificationResultV2(True, header, "Integridad y autenticidad verificadas (v2).")


def verify_v2_stream(path, key: bytes, key_id: bytes) -> VerificationResultV2:
    """Envoltorio delgado (C-5): autenticidad streaming de UN solo reader.

    Delega en ``core.streaming.authenticate_stream_file`` →
    ``_authenticate_stream(..., sink=None)``. NO reimplementa la autenticidad,
    NO materializa el contenedor en RAM, NO entrega contenido y NO invoca
    ``require_approval()``. ``valid=True`` solo tras agotar todos los tags y
    verificar el ``commit_tag``.
    """
    header = core.streaming.authenticate_stream_file(key, key_id, path)
    return VerificationResultV2(True, header, "Integridad y autenticidad verificadas (v2).")


def structural_check_v2(data: bytes) -> HeaderV2:
    return parse_header_v2(data[:HEADER_LEN_V2])


def structural_check(data: bytes) -> Header:
    header, _ = split_file(data)
    return header
