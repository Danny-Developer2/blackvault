"""Derivación de claves. Argon2id opcional NO habilitado (decisión 3).

v1.1 / SF-3 (dictamen V11-SEC-DESIGN-DECISION §2.3): la clave del registro de
cierre se deriva por HKDF-Expand con dominio separado desde la CLAVE MAESTRA,
nunca desde ``key_id`` (que aparece solo como contexto público en ``info``).
API real confirmada en cryptography 46.0.7 (acta V11-F2-VERIFICATION §1).
"""
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDFExpand

from ..config import settings
from ..errors.exceptions import AuthenticationError, KdfNotAvailableError

COMMIT_INFO_DOMAIN = b"BLACKVAULT/COMMIT/v1"


def is_available() -> bool:
    return settings.ARGON2ID_AVAILABLE


def derive_key_from_password(password: str, salt: bytes, **kwargs) -> bytes:
    raise KdfNotAvailableError()


def derive_commit_key(master_key: bytes, key_id: bytes, h_stream: bytes) -> bytes:
    """K_commit = HKDF-Expand(master_key, dominio || key_id || H_stream, 32).

    ``PRK`` es la clave maestra. ``key_id`` y ``H_stream`` son contexto público
    dentro de ``info``; jamás material de clave. Uso exclusivo: ``commit_tag``.
    """
    if (
        not isinstance(master_key, (bytes, bytearray))
        or len(master_key) != settings.KEY_LEN
        or not isinstance(key_id, (bytes, bytearray))
        or len(key_id) != settings.KEY_ID_LEN
        or not isinstance(h_stream, (bytes, bytearray))
    ):
        raise AuthenticationError()
    info = COMMIT_INFO_DOMAIN + bytes(key_id) + bytes(h_stream)
    return HKDFExpand(
        algorithm=hashes.SHA256(),
        length=settings.KEY_LEN,
        info=info,
    ).derive(bytes(master_key))
