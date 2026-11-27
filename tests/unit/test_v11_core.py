"""v1.1 núcleo: cabecera derivada, nonce global, HKDF y manifiesto canónico."""
import os
import struct

import pytest

from blackvault.config import settings
from blackvault.core import kdf, nonce as nonce_mod
from blackvault.errors.exceptions import (
    AuthenticationError,
    NonceBudgetExhaustedError,
    NonceReservationError,
    UnsafePathError,
    UnsupportedFormatError,
    UnsupportedVersionError,
)
from blackvault.integrity import format as fmt
from blackvault.integrity.format import (
    HEADER_LEN_V2,
    HEADER_V2_STRUCT,
    build_header_v2,
    parse_header_v2,
    parse_header,
)
from blackvault.integrity.manifest import (
    ENTRY_DIR,
    ENTRY_FILE,
    ManifestEntry,
    parse_manifest,
    serialize_manifest,
    wrap_payload,
    unwrap_payload,
)


# --- SF-4 / F-06: header_len derivado, nunca literal ---

def test_stream_max_file_size_allows_the_test_volume():
    # BA-V11-07 / v1.1-8: valor de prueba >= 1.3 GB + margen.
    assert settings.STREAM_MAX_FILE_SIZE >= int(1.3 * 1024 ** 3)
    assert settings.MAX_CHUNK_SIZE == 64 * 1024 * 1024
    assert settings.DEFAULT_CHUNK_SIZE == 1024 * 1024


def test_header_v2_length_is_derived_78_bytes():
    assert HEADER_LEN_V2 == HEADER_V2_STRUCT.size == 78
    assert sum(struct.calcsize(c) for c in
               ("8s", "H", "B", "B", "B", "16s", "B", "12s", "I", "Q", "I", "Q", "Q", "I")) == 78


def test_header_v2_build_parse_roundtrip_keeps_raw_for_aad(key):
    nonce = bytes(range(12))
    header = build_header_v2(key.key_id, nonce, 42, 16, 3, kind=fmt.KIND_FOLDER,
                             entry_count=7)
    assert len(header.raw) == 78
    assert header.raw[:8] == b"BLACKVLT"
    assert struct.unpack_from(">H", header.raw, 8)[0] == 2
    assert header.raw[10] == 0x01
    assert header.raw[11] == 0x02  # kind carpeta
    assert header.flags == 0x00
    assert header.metadata_len == 0  # SF-5: manifiesto en flujo
    reparsed = parse_header_v2(header.raw)
    assert reparsed.raw == header.raw  # AAD desde bytes leídos, no re-serializado
    assert reparsed.nonce == nonce
    assert reparsed.chunk_count == 3 and reparsed.entry_count == 7


@pytest.mark.parametrize("field,value", [
    ("version", 1), ("suite", 2), ("kind", 0x03), ("flags", 0x01),
    ("nonce_len", 13), ("header_len", 69), ("metadata_len", 4),
    ("chunk_size", 0), ("chunk_count", 0), ("plaintext_len", 2 ** 40),
    ("entry_count", settings.MAX_ENTRIES + 1),
])
def test_v2_format_and_quota_fields_are_rejected_early(key, field, value):
    header = build_header_v2(key.key_id, bytes(range(12)), 4, 4, 1)
    values = {
        "version": header.version, "suite": header.suite, "kind": header.kind,
        "flags": header.flags, "nonce_len": header.nonce_len,
        "header_len": header.header_len, "metadata_len": header.metadata_len,
        "chunk_size": header.chunk_size, "chunk_count": header.chunk_count,
        "plaintext_len": header.plaintext_len, "entry_count": header.entry_count,
    }
    values[field] = value
    raw = HEADER_V2_STRUCT.pack(
        b"BLACKVLT", values["version"], values["suite"], values["kind"],
        values["flags"], key.key_id, values["nonce_len"], header.nonce,
        values["header_len"], values["plaintext_len"], values["chunk_size"],
        values["chunk_count"], values["entry_count"], values["metadata_len"],
    )
    with pytest.raises(UnsupportedFormatError):
        parse_header_v2(raw)


def test_chunk_count_must_match_ceil_and_empty_file_uses_one(key):
    build_header_v2(key.key_id, bytes(12), 0, 16, 1)
    build_header_v2(key.key_id, bytes(12), 17, 16, 2)
    with pytest.raises(UnsupportedFormatError):
        build_header_v2(key.key_id, bytes(12), 17, 16, 1)


def test_v2_is_never_reinterpreted_by_the_v1_parser(key):
    raw = build_header_v2(key.key_id, bytes(12), 1, 16, 1).raw
    with pytest.raises(UnsupportedVersionError):
        parse_header(raw)  # analizador separado, sin degradación ni conversión


# --- SF-1 / SF-2 / F-04: nonce global monótono por clave ---

def test_nonce_is_prefix_plus_big_endian_64bit_counter():
    nonce = nonce_mod.build_nonce(b"\xaa\xbb\xcc\xdd", 0x0102030405060708)
    assert len(nonce) == settings.NONCE_LEN
    assert nonce[:4] == b"\xaa\xbb\xcc\xdd"
    assert nonce[4:] == struct.pack(">Q", 0x0102030405060708)
    assert nonce_mod.split_nonce(nonce) == (b"\xaa\xbb\xcc\xdd", 0x0102030405060708)


def test_nonce_counter_is_global_never_reset_per_operation(key, tmp_path):
    allocator = nonce_mod.NonceAllocator(tmp_path / "state")
    prefix_a, start_a = allocator.reserve(key.key_id, 3)
    prefix_b, start_b = allocator.reserve(key.key_id, 2)
    assert start_a == 0 and start_b == 3  # continúa, no reinicia
    assert len(prefix_a) == len(prefix_b) == 4
    # Un proceso nuevo que muere tras reservar no reutiliza el rango quemado.
    fresh = nonce_mod.NonceAllocator(tmp_path / "state")
    _, start_c = fresh.reserve(key.key_id, 1)
    assert start_c == 5
    assert allocator.peek(key.key_id) == 6


def test_nonce_counter_is_namespaced_per_key(key, other_key, tmp_path):
    allocator = nonce_mod.NonceAllocator(tmp_path / "state")
    assert allocator.reserve(key.key_id, 2)[1] == 0
    assert allocator.reserve(other_key.key_id, 2)[1] == 0
    assert allocator.reserve(key.key_id, 1)[1] == 2


def test_budget_exhaustion_rotates_before_limit(key, tmp_path):
    allocator = nonce_mod.NonceAllocator(tmp_path / "state", budget=10, margin=0)
    assert allocator.reserve(key.key_id, 9)[1] == 0
    with pytest.raises(NonceBudgetExhaustedError):
        allocator.reserve(key.key_id, 2)


def test_concurrent_reservers_fail_fast(key, tmp_path):
    import hashlib
    path = tmp_path / "state"
    path.mkdir()
    token = hashlib.sha256(key.key_id).hexdigest()[:32]
    lock = path / f"ctr-{token}.lock"
    fd = os.open(str(lock), os.O_CREAT | os.O_RDWR, 0o600)
    try:
        import fcntl
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(NonceReservationError):
            nonce_mod.NonceAllocator(path).reserve(key.key_id, 1)
    finally:
        os.close(fd)


# --- SF-3 / F-02: HKDF desde clave maestra, nunca key_id ---

def test_commit_key_uses_master_key_and_domain_separation(key, other_key):
    h = bytes(range(32))
    k1 = kdf.derive_commit_key(key.key, key.key_id, h)
    k2 = kdf.derive_commit_key(key.key, key.key_id, bytes(32))
    k3 = kdf.derive_commit_key(other_key.key, key.key_id, h)
    assert len(k1) == 32
    assert k1 != k2 and k1 != k3
    assert kdf.COMMIT_INFO_DOMAIN == b"BLACKVAULT/COMMIT/v1"


# --- SF-5: manifiesto canónico y rutas ---

def test_manifest_canonical_roundtrip_and_empty_dirs():
    entries = [
        ManifestEntry(ENTRY_DIR, "sub/vacío"),
        ManifestEntry(ENTRY_FILE, "sub/a.txt", 5, bytes(range(32))),
    ]
    parsed = parse_manifest(serialize_manifest(entries))
    assert [e.path for e in parsed] == ["sub/vacío", "sub/a.txt"]
    assert parsed[0].entry_type == ENTRY_DIR and parsed[1].content_len == 5


def test_manifest_traversal_is_rejected_before_any_use():
    with pytest.raises(UnsafePathError):
        ManifestEntry(ENTRY_FILE, "../secreto.txt", 1, bytes(32))


def test_manifest_entry_count_is_bounded_before_allocation(monkeypatch):
    monkeypatch.setattr(settings, "MAX_ENTRIES", 4)
    raw = struct.pack(">I", 999) + b"\x00" * 64
    with pytest.raises(UnsupportedFormatError):
        parse_manifest(raw)


def test_payload_prefix_roundtrip():
    payload = wrap_payload(b"manifiesto", [b"uno", b"dos"])
    manifest, contents = unwrap_payload(payload)
    assert manifest == b"manifiesto" and contents == b"unodos"


def test_nonce_state_is_persisted_atomically(key, tmp_path):
    """H-7: estado del contador con temporal + fsync + os.replace, sin huérfanos."""
    state_dir = tmp_path / "state"
    allocator = nonce_mod.NonceAllocator(state_dir)
    _, first = allocator.reserve(key.key_id, 3)
    assert first == 0
    state_files = list(state_dir.glob("ctr-*.state"))
    assert len(state_files) == 1
    assert state_files[0].read_text(encoding="ascii") == "3"
    assert list(state_dir.glob(".ctr-state-*.tmp")) == []
    # Un nuevo reservador continúa desde el valor persistido de forma atómica.
    _, second = nonce_mod.NonceAllocator(state_dir).reserve(key.key_id, 2)
    assert second == 3
    assert state_files[0].read_text(encoding="ascii") == "5"
