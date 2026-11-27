"""Cabecera canónica, versionado, codificación de claves y logging seguro."""
import json
import os
import struct

import pytest

from blackvault.config import settings
from blackvault.core import aead, kdf, streaming
from blackvault.errors.exceptions import (
    InvalidFormatError,
    InvalidKeyError,
    KdfNotAvailableError,
    StreamingNotApprovedError,
    UnsupportedVersionError,
)
from blackvault.files.safe_write import atomic_write_bytes
from blackvault.integrity.format import build_header, parse_header
from blackvault.keys.codec import decode_key, encode_key
from blackvault.keys.permissions import is_restricted
from blackvault.keys.store import KeyStore


def test_header_is_57_canonical_bytes(key):
    nonce = bytes(range(12))
    header = build_header(key.key_id, nonce, 1234)
    assert len(header.raw) == 57
    assert header.raw[:8] == b"BLACKVLT"
    assert struct.unpack_from(">H", header.raw, 8)[0] == 1
    assert header.raw[10] == 0x01  # suite AES-256-GCM
    assert header.raw[11] == 0x00  # modo operación única
    assert header.raw[12:28] == key.key_id
    assert header.raw[28] == 12
    assert header.raw[29:41] == nonce
    assert struct.unpack_from(">IQI", header.raw, 41) == (57, 1234, 0)
    assert header.algorithm == "AES-256-GCM"


def test_header_aad_uses_exact_bytes_read(key):
    header = build_header(key.key_id, bytes(range(12)), 5)
    reparsed = parse_header(header.raw)
    assert reparsed.raw == header.raw


def test_unsupported_version_is_rejected(key):
    header = build_header(key.key_id, bytes(range(12)), 0)
    tampered = bytearray(header.raw)
    struct.pack_into(">H", tampered, 8, 999)
    with pytest.raises(UnsupportedVersionError):
        parse_header(bytes(tampered))


def test_streaming_flag_is_rejected(key):
    header = build_header(key.key_id, bytes(range(12)), 0)
    tampered = bytearray(header.raw)
    tampered[11] = 0x01
    with pytest.raises(StreamingNotApprovedError):
        parse_header(bytes(tampered))


@pytest.mark.parametrize("flags", [0x02, 0x80, 0xFF])
def test_reserved_flag_bits_are_rejected(key, flags):
    header = build_header(key.key_id, bytes(range(12)), 0)
    tampered = bytearray(header.raw)
    tampered[11] = flags
    with pytest.raises(InvalidFormatError):
        parse_header(bytes(tampered))


def test_bad_magic_is_rejected(key):
    header = build_header(key.key_id, bytes(range(12)), 0)
    with pytest.raises(InvalidFormatError):
        parse_header(b"NOPEVLT!" + header.raw[8:])


def test_base64_strict_validation(key):
    text = encode_key(key.key)
    assert decode_key(text) == key.key
    assert decode_key("  " + text + " \n") == key.key
    with pytest.raises(InvalidKeyError):
        decode_key(text[:-2])          # longitud incorrecta
    with pytest.raises(InvalidKeyError):
        decode_key("!!" + text[2:])    # caracteres fuera de Base64


def test_key_store_file_has_0600_and_metadata_only(key, keystore):
    path = keystore.save(key)
    if settings.KEY_LEN and path.exists():
        assert is_restricted(path) is True
    metadata = key.metadata()
    assert set(metadata) == {"key_id", "created_at", "algorithm", "version"}
    assert "key_b64" not in metadata and "key" not in metadata


def test_chmod_failure_is_propagated_and_temp_removed(tmp_path, monkeypatch):
    def boom(fd, mode):
        raise OSError("chmod simulado fallido")

    monkeypatch.setattr(os, "fchmod", boom, raising=False)
    with pytest.raises(OSError):
        atomic_write_bytes(tmp_path / "clave.key", b"material")
    assert not (tmp_path / "clave.key").exists()
    assert list(tmp_path.glob(".blackvault-tmp-*")) == []


@pytest.mark.parametrize("bad_nonce", [b"", b"\x00" * 11, b"\x00" * 13])
def test_aead_validates_nonce_length(key, bad_nonce):
    with pytest.raises(InvalidFormatError):
        aead.encrypt(key.key, bad_nonce, b"datos", b"aad")
    with pytest.raises(InvalidFormatError):
        aead.decrypt(key.key, bad_nonce, b"c" * 16, b"aad")


def test_log_event_keeps_key_traceability_and_redacts_fields(monkeypatch, tmp_path, key):
    from blackvault.logging.secure_logger import log_event

    log_dir = tmp_path / "logs-aislados"
    monkeypatch.setenv("BLACKVAULT_LOG_DIR", str(log_dir))
    log_event("key_generated", key_id=key.key_id.hex(), path=str(tmp_path / "keys"), version=1)
    log_event("encrypt_ok", path="A" * 43 + "=", version=1)
    text = (log_dir / "blackvault.log").read_text(encoding="utf-8")
    assert "material_created" in text
    assert key.key_id.hex() in text
    assert "encrypt_ok" in text
    assert "[REDACTADO]" in text
    assert "[REDACTADO: campo sensible omitido]" not in text


def test_log_events_keep_real_names_field_redaction_and_fail_closed(monkeypatch, tmp_path, key):
    """S-02: material_created/imported/exported se registran con su nombre real."""
    from blackvault.logging.secure_logger import log_event

    log_dir = tmp_path / "logs-audit-s02"
    monkeypatch.setenv("BLACKVAULT_LOG_DIR", str(log_dir))
    log_event("material_created", key_id=key.key_id.hex(), path=str(tmp_path / "keys"), version=1)
    log_event("material_imported", key_id=key.key_id.hex(), version=1)
    log_event("material_exported", key_id=key.key_id.hex(), destination=str(tmp_path / "backup.json"))
    log_event("key_generated", key_id=key.key_id.hex(), version=1)
    log_event("encrypt_ok", path="A" * 43 + "=", key_id=key.key_id.hex(), version=1)
    log_event("material_leak", key_id=key.key_id.hex())  # desconocido: fail-closed

    text = (log_dir / "blackvault.log").read_text(encoding="utf-8")
    payloads = [json.loads(line) for line in text.splitlines()]
    assert [item["event"] for item in payloads] == [
        "material_created", "material_imported", "material_exported",
        "material_created", "encrypt_ok", "redacted_leak",
    ]
    assert all(item["key_id"] == key.key_id.hex() for item in payloads)
    assert payloads[4]["path"] == "[REDACTADO]"
    assert "A" * 43 + "=" not in text
    assert "redacted_created" not in text and "redacted_imported" not in text
    assert "redacted_exported" not in text and "[REDACTADO: campo sensible omitido]" not in text


def test_key_store_export_requires_explicit_overwrite(tmp_path, key, other_key):
    """S-01: la exportación es fail-closed; sólo overwrite=True reemplaza."""
    from blackvault.errors.exceptions import OverwriteError

    store = KeyStore(tmp_path / "keys")
    destination = tmp_path / "backups" / "backup.json"
    store.export(key, destination)
    original = destination.read_bytes()
    assert key.key_id.hex().encode("ascii") in original
    with pytest.raises(OverwriteError):
        store.export(other_key, destination)
    assert destination.read_bytes() == original
    store.export(other_key, destination, overwrite=True)
    replaced = destination.read_bytes()
    assert replaced != original
    assert other_key.key_id.hex().encode("ascii") in replaced


def test_atomic_writer_cleans_temp_on_exception(tmp_path):
    from blackvault.errors.exceptions import OverwriteError
    from blackvault.files.safe_write import AtomicWriter

    destination = tmp_path / "out.bin"
    with pytest.raises(RuntimeError):
        with AtomicWriter(destination) as writer:
            writer.write(b"parcial")
            raise RuntimeError("interrupción simulada")
    assert not destination.exists()
    assert list(tmp_path.glob(".blackvault-tmp-*")) == []


def test_atomic_writer_commit_and_overwrite_guard(tmp_path):
    from blackvault.errors.exceptions import OverwriteError
    from blackvault.files.safe_write import atomic_write_bytes

    destination = tmp_path / "out.bin"
    atomic_write_bytes(destination, b"uno")
    assert destination.read_bytes() == b"uno"
    with pytest.raises(OverwriteError):
        atomic_write_bytes(destination, b"dos")
    assert destination.read_bytes() == b"uno"
    assert list(tmp_path.glob(".blackvault-tmp-*")) == []


def test_streaming_barrier_is_not_implemented():
    with pytest.raises(StreamingNotApprovedError):
        streaming.encrypt_stream(b"x", b"y")
    with pytest.raises(StreamingNotApprovedError):
        streaming.decrypt_stream(b"x", b"y")


def test_argon2id_not_available_in_v1():
    assert kdf.is_available() is False
    with pytest.raises(KdfNotAvailableError):
        kdf.derive_key_from_password("pass", b"salt")
