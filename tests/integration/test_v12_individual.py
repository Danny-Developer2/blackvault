"""v1.2 archivos individuales: streaming v2, sin filtro, v1 legible y [06]/[07]."""
import base64
import hashlib
import struct
from pathlib import Path

import pytest

from blackvault import core
from blackvault.config import settings
from blackvault.errors.exceptions import (
    AuthenticationError,
    UnsupportedFormatError,
)
from blackvault.integrity import format as fmt
from blackvault.integrity.verifier import verify_v2_stream
from blackvault.keys.codec import encode_key
from blackvault.keys.key import KeyMaterial
from blackvault.services.decryption_service import DecryptionService
from blackvault.services.encryption_service import EncryptionService
from blackvault.services.folder_service import FolderService
from blackvault.services.info_service import InfoService
from blackvault.services.key_service import KeyService
from blackvault.services.verification_service import VerificationService
from blackvault.keys.store import KeyStore

from conftest import write_v1_file

MIB = 1024 * 1024


@pytest.fixture(autouse=True)
def v12_isolated_env(tmp_path, monkeypatch):
    monkeypatch.setenv("BLACKVAULT_NONCE_STATE_DIR", str(tmp_path / "nonce"))
    monkeypatch.setenv("BLACKVAULT_SPACE_FACTOR", "2.0")


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(4 * MIB), b""):
            digest.update(block)
    return digest.hexdigest()


def _make_file(path: Path, size: int) -> Path:
    block = bytes((i * 7 + 11) % 256 for i in range(1024 * 1024))
    remaining = size
    with path.open("wb") as handle:
        while remaining >= len(block):
            handle.write(block)
            remaining -= len(block)
        if remaining:
            handle.write(block[:remaining])
    return path


@pytest.mark.parametrize("name,size", [
    ("sample.iso", 65 * MIB + 1),  # >64 MiB: antes rechazado por MAX_FILE_SIZE
    ("sample.zip", MIB),
    ("sample.heic", MIB),
    ("sample.mp4", MIB),
])
def test_renamed_fixtures_are_accepted_without_content_filter(tmp_path, key, name, size):
    source = _make_file(tmp_path / name, size)
    container = EncryptionService().encrypt_file(source, key)
    assert container.name.endswith(".bvault")
    header = fmt.parse_header_v2(container.read_bytes()[:fmt.HEADER_LEN_V2])
    assert header.kind == settings.KIND_FILE and header.entry_count == 0
    assert header.plaintext_len == size
    recovered = DecryptionService().decrypt_file(container, key)
    assert _sha256(recovered) == _sha256(source)


def test_200_mib_roundtrip_hash_identical(tmp_path, key):
    source = _make_file(tmp_path / "200m.bin", 200 * MIB)
    container = EncryptionService().encrypt_file(source, key)
    recovered = DecryptionService().decrypt_file(container, key)
    assert _sha256(recovered) == _sha256(source)


def test_empty_individual_file_is_one_verified_chunk(tmp_path, key):
    source = tmp_path / "empty.dat"
    source.write_bytes(b"")
    container = EncryptionService().encrypt_file(source, key)
    header = fmt.parse_header_v2(container.read_bytes()[:fmt.HEADER_LEN_V2])
    assert header.chunk_count == 1 and header.plaintext_len == 0
    recovered = DecryptionService().decrypt_file(container, key)
    assert _sha256(recovered) == _sha256(source)


def _small_container(tmp_path, key) -> Path:
    source = tmp_path / "small.bin"
    source.write_bytes(b"0123456789ab")  # 12 bytes / chunk_size 4 -> 3 chunks
    return EncryptionService().encrypt_file(source, key, chunk_size=4)


def _write_tampered(tmp_path, original: Path, data: bytes, tag: str) -> Path:
    target = tmp_path / f"tamper-{tag}.bvault"
    target.write_bytes(data)
    return target


def _swap_chunks(raw: bytes) -> bytes:
    record = 12 + 4 + settings.TAG_LEN
    body_start = fmt.HEADER_LEN_V2
    body_end = body_start + 3 * record
    records = [raw[body_start + i * record: body_start + (i + 1) * record] for i in range(3)]
    records[0], records[1] = records[1], records[0]
    return raw[:body_start] + b"".join(records) + raw[body_end:]


@pytest.mark.parametrize("mutator", [
    "wrong_key", "flip_chunk", "truncate", "append", "bad_commit", "reorder",
])
def test_adversarial_failures_are_uniform_without_output(tmp_path, key, other_key, mutator):
    container = _small_container(tmp_path, key)
    data = bytearray(container.read_bytes())
    used_key = key
    if mutator == "wrong_key":
        used_key = KeyMaterial(
            key=other_key.key, key_id=key.key_id, created_at=other_key.created_at,
            algorithm=other_key.algorithm, version=other_key.version,
        )
    elif mutator == "flip_chunk":
        data[fmt.HEADER_LEN_V2 + 12 + 5] ^= 0x01
    elif mutator == "truncate":
        del data[-5:]
    elif mutator == "append":
        data.extend(b"X")
    elif mutator == "bad_commit":
        data[-1] ^= 0x01
    elif mutator == "reorder":
        data = bytearray(_swap_chunks(bytes(data)))

    bad = _write_tampered(tmp_path, container, bytes(data), mutator)
    with pytest.raises(AuthenticationError) as excinfo:
        DecryptionService().decrypt_file(bad, used_key)
    assert str(excinfo.value) == AuthenticationError.default_message
    assert not bad.with_name(bad.name[:-len(".bvault")] + "_file.dec").exists()
    assert list(tmp_path.glob(".blackvault-tmp-*")) == []


def test_v1_file_remains_readable_without_degradation(tmp_path, key, plain_file):
    v1 = write_v1_file(plain_file, key)
    before = v1.read_bytes()
    assert DecryptionService().decrypt_file(v1, key).read_bytes() == plain_file.read_bytes()
    assert VerificationService().verify_file(v1, key).header.version == 1
    assert v1.read_bytes() == before
    assert v1.with_name("documento.txt.dec").exists()


def test_verify_v2_stream_is_a_single_thin_authenticity_wrapper(tmp_path, key, monkeypatch):
    container = _small_container(tmp_path, key)
    calls = []
    original = core.streaming._authenticate_stream

    def spy(stream, key_arg, key_id, sink=None):
        calls.append({"sink": sink})
        return original(stream, key_arg, key_id, sink=sink)

    monkeypatch.setattr(core.streaming, "_authenticate_stream", spy)
    result = VerificationService().verify_file(container, key)
    assert result.valid is True and result.header.version == 2
    assert len(calls) == 1 and calls[0]["sink"] is None
    direct = verify_v2_stream(container, key.key, key.key_id)
    assert direct.valid is True and len(calls) == 2


def test_info_v2_without_key_is_explicitly_unverified(tmp_path, key):
    container = _small_container(tmp_path, key)
    service = InfoService(KeyService(KeyStore(tmp_path / "ks")))
    info = service.file_info(container)
    assert info["autenticidad"] == "sin verificar"
    assert info["verified"] is False and info["confiable"] is False
    assert "sin verificar" in info["advertencia"]
    assert "nonce" not in {k.lower() for k in info}


def test_info_with_key_rejects_tampered_container(tmp_path, key):
    container = _small_container(tmp_path, key)
    data = bytearray(container.read_bytes())
    data[-1] ^= 0x01
    bad = _write_tampered(tmp_path, container, bytes(data), "info-bad")
    service = InfoService(KeyService(KeyStore(tmp_path / "ks")))
    with pytest.raises(AuthenticationError):
        service.file_info(bad, key=key)


def test_decrypt_file_rejects_folder_container(tmp_path, key):
    root = tmp_path / "carpeta"
    root.mkdir()
    (root / "a.txt").write_bytes(b"contenido")
    container = FolderService().encrypt_folder(root, key)
    with pytest.raises(UnsupportedFormatError):
        DecryptionService().decrypt_file(container, key)
    assert not container.with_name("carpeta_file.dec").exists()


def test_no_secrets_or_nonces_in_logs_v12(tmp_path, key, monkeypatch):
    from blackvault.core import nonce as nonce_mod
    from blackvault.logging.secure_logger import log_event

    seeded = b"\xde\xad\xbe\xef"
    monkeypatch.setattr(nonce_mod, "random_prefix", lambda: seeded)
    log_dir = tmp_path / "logs-v12"
    monkeypatch.setenv("BLACKVAULT_LOG_DIR", str(log_dir))
    log_event("v12_probe", key_id=key.key_id.hex())  # trazabilidad pública

    container = _small_container(tmp_path, key)
    header = fmt.parse_header_v2(container.read_bytes()[:fmt.HEADER_LEN_V2])
    commit_tag = container.read_bytes()[-settings.TAG_LEN:]
    DecryptionService().decrypt_file(container, key)
    VerificationService().verify_file(container, key)
    InfoService(KeyService(KeyStore(tmp_path / "ks"))).file_info(container)

    text = (log_dir / "blackvault.log").read_text(encoding="utf-8")
    key_b64 = encode_key(key.key)
    assert key_b64 not in text
    for secret in (key.key, header.nonce, commit_tag):
        assert secret.hex() not in text
        assert base64.b64encode(secret).decode("ascii") not in text
    assert "encrypt_ok" in text and "decrypt_ok" in text


def test_modified_chunk_index_is_rejected_uniformly(tmp_path, key):
    container = _small_container(tmp_path, key)
    raw = bytearray(container.read_bytes())
    struct.pack_into(">Q", raw, fmt.HEADER_LEN_V2, 99)  # índice del primer chunk
    bad = _write_tampered(tmp_path, container, bytes(raw), "index")
    with pytest.raises(AuthenticationError):
        DecryptionService().decrypt_file(bad, key)
