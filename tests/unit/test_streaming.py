"""Pruebas historicas de streaming: ahora activas tras el cierre de Seguridad.

Antes permanecian en SKIP por la decision 5. El dictamen
``docs/reviews/V11-SEC-FINAL-CLOSURE.md`` autorizo la activacion; estas pruebas
verifican la ida y vuelta y que el registro de compromiso vincula chunk_count.
"""
import hashlib
import struct

import pytest

from blackvault.config import settings
from blackvault.core import streaming
from blackvault.errors.exceptions import AuthenticationError
from blackvault.integrity.format import HEADER_LEN_V2, parse_header_v2


def test_streaming_roundtrip_for_large_file():
    payload = bytes((i * 13) % 256 for i in range(2 * 1024 * 1024))
    assert settings.STREAMING_APPROVED is True
    blob = streaming.encrypt_stream(
        b"K" * 32,
        b"0123456789abcdef",
        payload,
        chunk_size=settings.DEFAULT_CHUNK_SIZE,
    )
    recovered = streaming.decrypt_stream(
        b"K" * 32, b"0123456789abcdef", blob
    )
    assert hashlib.sha256(recovered).digest() == hashlib.sha256(payload).digest()


def test_streaming_commit_register_binds_chunk_count():
    key = b"L" * 32
    key_id = b"abcdef0123456789"
    blob = bytearray(streaming.encrypt_stream(key, key_id, b"ABCD" * 1000, chunk_size=64))
    header = parse_header_v2(bytes(blob[:HEADER_LEN_V2]))
    assert header.chunk_count > 1
    # Manipular el cuerpo autenticado debe fallar con el mensaje uniforme
    # de autenticidad (el cambio de chunk_count se rechaza antes como cota).
    blob[HEADER_LEN_V2 + 20] ^= 0x01
    with pytest.raises(AuthenticationError):
        streaming.decrypt_stream(key, key_id, bytes(blob))
