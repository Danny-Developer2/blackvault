"""Verificación independiente: NO entrega contenido descifrado (RF-13)."""
from dataclasses import dataclass

from .. import core
from ..errors.exceptions import AuthenticationError
from .format import Header, split_file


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


def structural_check(data: bytes) -> Header:
    header, _ = split_file(data)
    return header
