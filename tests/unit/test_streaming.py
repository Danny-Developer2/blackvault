"""Pruebas específicas de streaming: BLOQUEADAS por decisión 5.

Se mantienen explícitamente en SKIP con el motivo exigido; no se simula
ningún procesamiento por bloques.
"""
import pytest

STREAMING_REASON = "pendiente de aprobación de Seguridad"


@pytest.mark.skip(reason=STREAMING_REASON)
def test_streaming_roundtrip_for_large_file():
    raise AssertionError("No implementado: requiere revisión criptográfica.")


@pytest.mark.skip(reason=STREAMING_REASON)
def test_streaming_commit_register_binds_chunk_count():
    raise AssertionError("No implementado: requiere revisión criptográfica.")
