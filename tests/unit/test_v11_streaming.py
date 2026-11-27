"""v1.1 streaming: round trip y batería adversarial (P-15..P-26, F-07)."""
import struct

import pytest

from blackvault.config import settings
from blackvault.core import nonce as nonce_mod, streaming
from blackvault.core.nonce import NonceAllocator
from blackvault.errors.exceptions import (
    AuthenticationError,
    NonceBudgetExhaustedError,
    StreamingNotApprovedError,
    UnsupportedFormatError,
)
from blackvault.integrity.format import (
    HEADER_LEN_V2,
    HEADER_V2_STRUCT,
    parse_header_v2,
)


def _split(blob):
    header = parse_header_v2(blob[:HEADER_LEN_V2])
    body = blob[HEADER_LEN_V2:]
    records = []
    offset = 0
    for _ in range(header.chunk_count):
        index, clen = struct.unpack_from(">QI", body, offset)
        start = offset
        offset += 12 + clen + 16
        records.append((index, clen, bytearray(body[start:offset])))
    return header, records, bytearray(body[offset:])


def _join(header, records, commit):
    return header.raw + b"".join(bytes(r[2]) for r in records) + bytes(commit)


def _blob(key, data, chunk_size=16):
    return streaming.encrypt_stream(key.key, key.key_id, data, chunk_size=chunk_size)


def test_streaming_roundtrip(v11_enabled, key):
    payload = bytes((i * 7) % 256 for i in range(4096))
    blob = _blob(key, payload, chunk_size=64)
    assert streaming.decrypt_stream(key.key, key.key_id, blob) == payload


def test_streaming_multiple_chunks_and_all_tags_verified(v11_enabled, key):
    payload = b"ABCD" * 100
    blob = _blob(key, payload, chunk_size=32)
    header, records, commit = _split(blob)
    assert header.chunk_count == 13 and len(commit) == 16


def test_tampered_intermediate_chunk_is_rejected_uniformly(v11_enabled, key):
    blob = _blob(key, b"X" * 200, chunk_size=32)
    header, records, commit = _split(blob)
    records[2][2][-1] ^= 0x01  # etiqueta del chunk intermedio
    with pytest.raises(AuthenticationError):
        streaming.decrypt_stream(key.key, key.key_id, _join(header, records, commit))


def test_truncated_last_chunk_and_commit(v11_enabled, key):
    blob = _blob(key, b"Y" * 100, chunk_size=32)
    for bad in (blob[:-3], blob[:-16]):
        with pytest.raises(AuthenticationError):
            streaming.decrypt_stream(key.key, key.key_id, bad)


def test_reordered_chunks_are_rejected(v11_enabled, key):
    blob = _blob(key, b"Z" * 100, chunk_size=32)
    header, records, commit = _split(blob)
    records[0], records[1] = records[1], records[0]
    with pytest.raises(AuthenticationError):
        streaming.decrypt_stream(key.key, key.key_id, _join(header, records, commit))


def test_duplicated_chunk_is_rejected(v11_enabled, key):
    import copy
    blob = _blob(key, b"W" * 100, chunk_size=32)
    header, records, commit = _split(blob)
    duplicate = copy.deepcopy(records[0])
    duplicate = (header.chunk_count, duplicate[1], duplicate[2])
    new_records = records + [duplicate]
    # Reconstruir cabecera coherente para que falle por autenticidad, no por cota.
    values = list(HEADER_V2_STRUCT.unpack(header.raw))
    values[9] = header.plaintext_len + duplicate[1]  # plaintext_len
    values[11] = header.chunk_count + 1             # chunk_count
    new_header = parse_header_v2(HEADER_V2_STRUCT.pack(*values))
    with pytest.raises(AuthenticationError):
        streaming.decrypt_stream(
            key.key, key.key_id, _join(new_header, new_records, commit),
        )


def test_invalid_commit_tag_is_rejected(v11_enabled, key):
    blob = _blob(key, b"C" * 100, chunk_size=32)
    header, records, commit = _split(blob)
    commit[0] ^= 0x01
    with pytest.raises(AuthenticationError):
        streaming.decrypt_stream(key.key, key.key_id, _join(header, records, commit))


def test_commit_from_another_operation_is_rejected(v11_enabled, key):
    first = _blob(key, b"A" * 100, chunk_size=32)
    second = _blob(key, b"B" * 100, chunk_size=32)
    h1, r1, _ = _split(first)
    _, _, commit2 = _split(second)
    with pytest.raises(AuthenticationError):
        streaming.decrypt_stream(key.key, key.key_id, _join(h1, r1, commit2))


def test_bytes_appended_after_commit_are_rejected(v11_enabled, key):
    blob = _blob(key, b"D" * 40, chunk_size=16)
    with pytest.raises(AuthenticationError):
        streaming.decrypt_stream(key.key, key.key_id, blob + b"\x00")


def test_empty_file_has_one_verified_chunk_without_early_return(v11_enabled, key):
    blob = _blob(key, b"", chunk_size=64)
    header, records, commit = _split(blob)
    assert header.chunk_count == 1 and records[0][1] == 0
    assert streaming.decrypt_stream(key.key, key.key_id, blob) == b""
    records[0][2][-1] ^= 0x01
    with pytest.raises(AuthenticationError):
        streaming.decrypt_stream(key.key, key.key_id, _join(header, records, commit))
    with pytest.raises(AuthenticationError):
        streaming.decrypt_stream(key.key, key.key_id, blob + b"\x00")


def test_nonce_counter_is_global_across_operations(v11_enabled, key, tmp_path):
    counters = []
    nonces = []
    for i in range(3):
        blob = _blob(key, f"operacion-{i}".encode(), chunk_size=8)
        prefix, counter = nonce_mod.split_nonce(parse_header_v2(blob[:78]).nonce)
        counters.append(counter)
        nonces.append(prefix + struct.pack(">Q", counter))
    assert counters == sorted(set(counters))  # monótono, nunca reiniciado
    assert len(set(nonces)) == 3


def test_gcm_budget_exhaustion_is_rejected_before_encrypting(v11_enabled, key, tmp_path):
    allocator = NonceAllocator(tmp_path / "state", budget=4, margin=0)
    with pytest.raises(NonceBudgetExhaustedError):
        streaming.encrypt_stream(key.key, key.key_id, b"X" * 100,
                                 chunk_size=8, allocator=allocator)


def test_commit_invocation_is_counted_in_budget(v11_enabled, key, tmp_path):
    allocator = NonceAllocator(tmp_path / "state", budget=6, margin=0)
    # 3 chunks + 1 commit = 4 reservas; cabe. Con budget=4 falla al pedir 5.
    blob = streaming.encrypt_stream(key.key, key.key_id, b"X" * 24,
                                    chunk_size=8, allocator=allocator)
    assert streaming.decrypt_stream(key.key, key.key_id, blob) == b"X" * 24
    with pytest.raises(NonceBudgetExhaustedError):
        streaming.encrypt_stream(key.key, key.key_id, b"X" * 32,
                                 chunk_size=8, allocator=allocator)


@pytest.mark.parametrize("field,value", [("version", 9), ("flags", 0x80),
                                         ("chunk_size", 0), ("chunk_count", 0)])
def test_format_fields_fail_with_operational_error(v11_enabled, key, field, value):
    blob = bytearray(_blob(key, b"A" * 40, chunk_size=16))
    header = parse_header_v2(bytes(blob[:78]))
    values = list(HEADER_V2_STRUCT.unpack(header.raw))
    idx = {"version": 1, "flags": 4, "chunk_size": 9, "chunk_count": 10}[field]
    values[idx] = value
    blob[:78] = HEADER_V2_STRUCT.pack(*values)
    with pytest.raises(UnsupportedFormatError):
        streaming.decrypt_stream(key.key, key.key_id, bytes(blob))


def test_all_authenticity_failures_share_one_message(v11_enabled, key):
    messages = []
    blob = _blob(key, b"M" * 100, chunk_size=32)
    header, records, commit = _split(blob)
    variants = []
    tampered = bytearray(blob)
    tampered[-1] ^= 0x01
    variants.append(bytes(tampered))
    variants.append(blob[:-5])
    variants.append(blob + b"\x00")
    r2 = [list(r) for r in records]
    r2[0], r2[1] = r2[1], r2[0]
    variants.append(_join(header, r2, commit))
    c = bytearray(commit); c[0] ^= 0x01
    variants.append(_join(header, records, c))
    # H-3: manipulación del contador del nonce (offset 41 = último byte del
    # uint64 del nonce, campo cubierto por H_stream en el AAD). Debe caer en
    # la MISMA clase de autenticidad, nunca en UnsupportedFormatError.
    nonce_tampered = bytearray(blob)
    nonce_tampered[41] ^= 0x01
    variants.append(bytes(nonce_tampered))
    for variant in variants:
        with pytest.raises(AuthenticationError) as exc:
            streaming.decrypt_stream(key.key, key.key_id, variant)
        messages.append(exc.value.message)
    assert len(set(messages)) == 1
    assert messages[0] == AuthenticationError.default_message


def test_barrier_is_approved_by_security():
    # El cierre final de Seguridad autorizo la activacion del producto.
    assert settings.STREAMING_APPROVED is True
    with pytest.raises(UnsupportedFormatError):
        streaming.encrypt_stream(b"x", b"y")
