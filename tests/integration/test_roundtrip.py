"""Cifrado, descifrado, integridad y seguridad de archivos (RF-01..RF-19)."""
import os
import struct
from pathlib import Path

import pytest

from blackvault.config import settings
from blackvault.errors.exceptions import (
    AuthenticationError,
    FileNotFoundBVError,
    FileTooLargeError,
    KeyIdRequiredError,
    OverwriteError,
    UnsupportedFormatError,
    UnsupportedVersionError,
)
from blackvault.integrity.format import HEADER_LEN_V2, parse_header_v2, split_file
from blackvault.keys.codec import encode_key
from blackvault.keys.key import KeyMaterial
from blackvault.keys.store import KeyStore
from blackvault.services.decryption_service import DecryptionService
from blackvault.services.encryption_service import EncryptionService
from blackvault.services.info_service import InfoService
from blackvault.services.key_service import KeyService
from blackvault.services.verification_service import VerificationService


def _decryption_output(path: Path) -> Path:
    if path.name.endswith(".bvault"):
        name = path.name[:-len(".bvault")] + "_file.dec"
    elif path.name.endswith(".enc"):
        name = path.name[:-4] + ".dec"
    else:
        name = path.name + ".dec"
    return path.with_name(name)


def test_01_encrypt_then_decrypt(plain_file, key):
    encrypted = EncryptionService().encrypt_file(plain_file, key)
    decrypted = DecryptionService().decrypt_file(encrypted, key)
    assert decrypted.read_bytes() == plain_file.read_bytes()


def test_02_and_03_sha256_original_vs_recovered(plain_file, key, sha256):
    encrypted = EncryptionService().encrypt_file(plain_file, key)
    decrypted = DecryptionService().decrypt_file(encrypted, key)
    assert sha256(decrypted.read_bytes()) == sha256(plain_file.read_bytes())


def test_04_original_unchanged_and_bvault_extension(plain_file, key, sha256):
    before = sha256(plain_file.read_bytes())
    encrypted = EncryptionService().encrypt_file(plain_file, key)
    assert encrypted.name.endswith(".bvault")
    header = parse_header_v2(encrypted.read_bytes()[:HEADER_LEN_V2])
    assert header.version == 2 and header.kind == settings.KIND_FILE
    assert header.entry_count == 0 and header.metadata_len == 0
    assert sha256(plain_file.read_bytes()) == before
    assert plain_file.exists()


def test_05_wrong_key_rejected_without_output(enc_file, other_key):
    with pytest.raises(AuthenticationError):
        DecryptionService().decrypt_file(enc_file, other_key)
    assert not _decryption_output(enc_file).exists()


def test_06_wrong_key_bytes_same_key_id_rejected(enc_file, key, other_key):
    impostor = KeyMaterial(
        key=other_key.key, key_id=key.key_id, created_at=other_key.created_at,
        algorithm=other_key.algorithm, version=other_key.version,
    )
    with pytest.raises(AuthenticationError):
        DecryptionService().decrypt_file(enc_file, impostor)
    assert not _decryption_output(enc_file).exists()


def test_07_one_byte_tamper_detected(enc_file, key, tmp_path):
    data = bytearray(enc_file.read_bytes())
    data[-1] ^= 0x01
    tampered = tmp_path / "tampered.enc"
    tampered.write_bytes(bytes(data))
    with pytest.raises(AuthenticationError):
        DecryptionService().decrypt_file(tampered, key)
    assert not _decryption_output(tampered).exists()


def test_08_header_nonce_tamper_detected(enc_file, key, tmp_path):
    data = bytearray(enc_file.read_bytes())
    data[30] ^= 0x01  # el nonce forma parte del AAD
    tampered = tmp_path / "aad-tampered.enc"
    tampered.write_bytes(bytes(data))
    with pytest.raises(AuthenticationError):
        DecryptionService().decrypt_file(tampered, key)
    assert not _decryption_output(tampered).exists()


def test_09_truncation_detected(enc_file, key, tmp_path):
    truncated = tmp_path / "truncated.enc"
    truncated.write_bytes(enc_file.read_bytes()[:-5])
    with pytest.raises(AuthenticationError):
        DecryptionService().decrypt_file(truncated, key)
    assert not _decryption_output(truncated).exists()


def test_10_empty_file_roundtrip(tmp_path, key, sha256):
    empty = tmp_path / "empty.dat"
    empty.write_bytes(b"")
    encrypted = EncryptionService().encrypt_file(empty, key)
    encrypted_bytes = encrypted.read_bytes()
    header = parse_header_v2(encrypted_bytes[:HEADER_LEN_V2])
    assert header.plaintext_len == 0 and header.chunk_count == 1
    assert len(encrypted_bytes) == HEADER_LEN_V2 + 12 + settings.TAG_LEN + settings.TAG_LEN
    decrypted = DecryptionService().decrypt_file(encrypted, key)
    assert sha256(decrypted.read_bytes()) == sha256(b"")


def test_11_large_file_within_limit(tmp_path, key, sha256):
    payload = bytes((i % 251) for i in range(1024 * 1024))
    large = tmp_path / "large.bin"
    large.write_bytes(payload)
    encrypted = EncryptionService().encrypt_file(large, key)
    decrypted = DecryptionService().decrypt_file(encrypted, key)
    assert sha256(decrypted.read_bytes()) == sha256(payload)


def test_12_file_above_limit_rejected(tmp_path, key, monkeypatch):
    # v1.2: el límite operativo de 64 MiB no aplica a streaming; la cota es
    # STREAM_MAX_FILE_SIZE (8 GiB por defecto). Se reduce en memoria para
    # probar el rechazo sin escribir 8 GiB en disco.
    monkeypatch.setattr(settings, "STREAM_MAX_FILE_SIZE", 1024)
    huge = tmp_path / "huge.bin"
    huge.write_bytes(b"x" * 2048)
    with pytest.raises(UnsupportedFormatError) as excinfo:
        EncryptionService().encrypt_file(huge, key)
    assert "Formato o cota no soportada" in str(excinfo.value)
    assert not huge.with_name(huge.name + ".bvault").exists()


def test_13_nonexistent_path_rejected(tmp_path, key):
    with pytest.raises(FileNotFoundBVError):
        EncryptionService().encrypt_file(tmp_path / "no-existe.txt", key)


def test_14_overwrite_protection(plain_file, key):
    destination = plain_file.with_name(plain_file.name + ".bvault")
    destination.write_bytes(b"ARCHIVO PREEXISTENTE")
    with pytest.raises(OverwriteError):
        EncryptionService().encrypt_file(plain_file, key, overwrite=False)
    assert destination.read_bytes() == b"ARCHIVO PREEXISTENTE"
    EncryptionService().encrypt_file(plain_file, key, overwrite=True)
    assert destination.read_bytes() != b"ARCHIVO PREEXISTENTE"


def test_15_verification_without_delivering_content(enc_file, key, tmp_path):
    result = VerificationService().verify_file(enc_file, key)
    assert result.valid is True
    assert result.header.version == 1
    data = bytearray(enc_file.read_bytes())
    data[20] ^= 0x01  # key_id también está cubierto por el AAD
    tampered = tmp_path / "bad-id.enc"
    tampered.write_bytes(bytes(data))
    with pytest.raises(AuthenticationError):
        VerificationService().verify_file(tampered, key)


def test_16_file_info_without_decrypting(enc_file, key):
    store = KeyStore(enc_file.parent / "keystore")
    info = InfoService(KeyService(store)).file_info(enc_file)
    assert info["version"] == 1
    assert info["algorithm"] == "AES-256-GCM"
    assert info["key_id"] == key.key_id.hex()
    assert info["plaintext_len"] > 0
    assert info["mode"] == "single-operation"
    assert "nonce" not in info  # sólo metadatos: nunca nonce crudo


def test_17_unsupported_version_rejected_by_info(enc_file, tmp_path):
    data = bytearray(enc_file.read_bytes())
    struct.pack_into(">H", data, 8, 99)
    bad = tmp_path / "v99.enc"
    bad.write_bytes(bytes(data))
    store = KeyStore(tmp_path / "ks")
    with pytest.raises(UnsupportedVersionError):
        InfoService(KeyService(store)).file_info(bad)


def test_18_unique_nonce_per_operation(plain_file, key):
    first = EncryptionService().encrypt_file(plain_file, key)
    other = plain_file.with_name(plain_file.name + "-2.txt")
    other.write_bytes(plain_file.read_bytes())
    second = EncryptionService().encrypt_file(other, key)
    h1 = parse_header_v2(first.read_bytes()[:HEADER_LEN_V2])
    h2 = parse_header_v2(second.read_bytes()[:HEADER_LEN_V2])
    assert h1.nonce != h2.nonce


def test_19_key_export_import_roundtrip(plain_file, key, keystore, tmp_path):
    service = KeyService(keystore)
    service.generate_key()
    backup = tmp_path / "backup.key.json"
    service.export_key(key, backup)
    imported = KeyService(KeyStore(tmp_path / "imported")).import_key(backup)
    assert imported.key == key.key
    encrypted = EncryptionService().encrypt_file(plain_file, imported)
    decrypted = DecryptionService().decrypt_file(encrypted, imported)
    assert decrypted.read_bytes() == plain_file.read_bytes()


def test_20_no_key_material_in_logs(plain_file, key):
    encrypted = EncryptionService().encrypt_file(plain_file, key)
    DecryptionService().decrypt_file(encrypted, key)
    VerificationService().verify_file(encrypted, key)
    secret_b64 = encode_key(key.key)
    log_path = Path(os.environ["BLACKVAULT_LOG_DIR"]) / "blackvault.log"
    assert log_path.is_file()
    text = log_path.read_text(encoding="utf-8")
    assert secret_b64 not in text
    assert key.key.hex() not in text
    assert "encrypt_ok" in text and "decrypt_ok" in text


def test_21_base64_text_backup_preserves_key_id_and_decrypts(plain_file, key, tmp_path, sha256):
    """H-01: cifrar -> exportar Base64 con ID -> importar como texto -> descifrar."""
    service = KeyService(KeyStore(tmp_path / "keys-originales"))
    service.store.save(key)
    backup_text = service.export_string(key)
    assert ":" in backup_text
    assert backup_text.split(":", 1)[0] == key.key_id.hex()
    encrypted = EncryptionService().encrypt_file(plain_file, key)
    imported = KeyService(KeyStore(tmp_path / "keys-importadas")).import_key(backup_text)
    assert imported.key_id == key.key_id
    assert imported.key == key.key
    decrypted = DecryptionService().decrypt_file(encrypted, imported)
    assert sha256(decrypted.read_bytes()) == sha256(plain_file.read_bytes())


def test_22_pure_base64_without_id_is_rejected_until_id_is_supplied(tmp_path, key):
    store = KeyStore(tmp_path / "keys")
    with pytest.raises(KeyIdRequiredError):
        store.import_backup(encode_key(key.key))
    imported = store.import_backup(encode_key(key.key), key_id=key.key_id.hex())
    assert imported.key_id == key.key_id
    assert imported.key == key.key


def test_23_importing_existing_key_id_requires_confirmation(tmp_path, key):
    store = KeyStore(tmp_path / "keys")
    store.save(key)
    backup_text = f"{key.key_id.hex()}:{encode_key(key.key)}"
    with pytest.raises(OverwriteError):
        store.import_backup(backup_text)
    imported = store.import_backup(backup_text, overwrite=True)
    assert imported.key_id == key.key_id
    assert imported.key == key.key


def test_24_all_post_header_failures_share_one_message(enc_file, key, other_key, tmp_path):
    """H-06: clave incorrecta, manipulación y truncado no divergen."""
    messages = []
    with pytest.raises(AuthenticationError) as wrong:
        DecryptionService().decrypt_file(enc_file, other_key)
    messages.append(wrong.value.message)
    data = bytearray(enc_file.read_bytes())
    data[-1] ^= 0x01
    tampered = tmp_path / "tamper.enc"
    tampered.write_bytes(bytes(data))
    with pytest.raises(AuthenticationError) as tamper:
        DecryptionService().decrypt_file(tampered, key)
    messages.append(tamper.value.message)
    truncated = tmp_path / "trunc.enc"
    truncated.write_bytes(enc_file.read_bytes()[:-5])
    with pytest.raises(AuthenticationError) as trunc:
        DecryptionService().decrypt_file(truncated, key)
    messages.append(trunc.value.message)
    assert len(set(messages)) == 1


def test_25_interrupted_encryption_leaves_no_partial(tmp_path, plain_file, key, monkeypatch):
    """H-16: interrupción real del flujo, sin .part huérfano ni salida final."""
    from blackvault.files import safe_write

    class InterruptingWriter(safe_write.AtomicWriter):
        def commit(self):
            self.write(b"parcial")
            raise KeyboardInterrupt("INTERRUPCION-SIMULADA-H16")

    from blackvault.core import streaming
    monkeypatch.setattr(safe_write, "AtomicWriter", InterruptingWriter)
    # [01] usa el pipeline v2, que importa AtomicWriter por nombre en core/.
    monkeypatch.setattr(streaming, "AtomicWriter", InterruptingWriter)
    destination = plain_file.with_name(plain_file.name + ".bvault")
    with pytest.raises(KeyboardInterrupt):
        EncryptionService().encrypt_file(plain_file, key)
    assert not destination.exists()
    assert list(tmp_path.glob(".blackvault-tmp-*")) == []
