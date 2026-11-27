"""v1.1 carpetas B1: integridad, arbol, hook, temporal y compatibilidad."""
import base64
import hashlib
import os
import struct
import subprocess
import sys
from pathlib import Path

import pytest

from blackvault.config import settings
from blackvault.core import nonce as nonce_mod, streaming
from blackvault.errors.exceptions import (
    AuthenticationError,
    DestinationExistsError,
    InsufficientSpaceError,
    StreamingNotApprovedError,
    UnsafePathError,
    UnsupportedFormatError,
)
from blackvault.integrity.format import HEADER_LEN_V2, parse_header_v2
from blackvault.integrity.verifier import verify_v2
from blackvault.integrity.manifest import ENTRY_FILE, serialize_manifest, ManifestEntry
from blackvault.keys.key import KeyMaterial
from blackvault.services.decryption_service import DecryptionService
from blackvault.services.encryption_service import EncryptionService
from blackvault.services.folder_service import FolderService
from blackvault.services.info_service import InfoService
from blackvault.services.key_service import KeyService
from blackvault.services.verification_service import VerificationService
from blackvault.keys.store import KeyStore

ROOT = Path(__file__).resolve().parents[2]


def _sample_tree(tmp_path: Path) -> Path:
    root = tmp_path / "origen"
    (root / "sub" / "vacío").mkdir(parents=True)
    (root / "a.txt").write_bytes(b"contenido A\n" * 20)
    (root / "sub" / "ñame-ÜNICODE.dat").write_bytes(bytes(range(256)) * 4)
    (root / "MIXTO.JPG").write_bytes(b"\xff\xd8\xff" + b"x" * 500)
    return root


def _relative_tree(base: Path) -> set:
    return {str(p.relative_to(base)) for p in base.rglob("*")}


def test_folder_streaming_available_after_approval(tmp_path, key):
    root = _sample_tree(tmp_path)
    container = FolderService().encrypt_folder(root, key)
    assert container.exists() and container.name.endswith(".bvault")


def test_folder_roundtrip_preserves_paths_names_empty_dirs_and_hashes(v11_enabled, key, tmp_path):
    root = _sample_tree(tmp_path)
    container = FolderService().encrypt_folder(root, key)
    assert container.name.endswith(".bvault")
    dest = tmp_path / "restaurada"
    FolderService().decrypt_folder(container, key, destination=dest)
    assert _relative_tree(root) == _relative_tree(dest)
    for path in root.rglob("*"):
        if path.is_file():
            recovered = dest / path.relative_to(root)
            assert hashlib.sha256(recovered.read_bytes()).digest() == \
                   hashlib.sha256(path.read_bytes()).digest()
    assert (dest / "sub" / "vacío").is_dir()


def test_tampered_manifest_chunk_is_rejected_without_tree(v11_enabled, key, tmp_path):
    root = _sample_tree(tmp_path)
    container = FolderService().encrypt_folder(root, key)
    raw = bytearray(container.read_bytes())
    raw[HEADER_LEN_V2 + 12 + 5] ^= 0x01  # ciphertext del primer chunk (manifiesto)
    bad = tmp_path / "manipulado.bvault"
    bad.write_bytes(bytes(raw))
    dest = tmp_path / "no-debe-existir"
    with pytest.raises(AuthenticationError):
        FolderService().decrypt_folder(bad, key, destination=dest)
    assert not dest.exists()
    assert list(tmp_path.glob(".blackvault-tree-*")) == []


def test_authenticated_manifest_path_traversal_is_revalidated(v11_enabled, key, tmp_path):
    # Manifiesto forjado con '../' (autenticado: se cifra con la clave correcta).
    entry = struct.pack(">BIQ32s", ENTRY_FILE, 10, 4, bytes(range(32))) + b"../secreto"
    manifest = struct.pack(">I", 1) + entry
    payload = struct.pack(">Q", len(manifest)) + manifest + b"ABCD"
    blob = streaming.encrypt_stream(
        key.key, key.key_id, payload, kind=settings.KIND_FOLDER, entry_count=1,
    )
    forged = tmp_path / "traversal.bvault"
    forged.write_bytes(blob)
    dest = tmp_path / "destino"
    with pytest.raises(UnsafePathError):
        FolderService().decrypt_folder(forged, key, destination=dest)
    assert not dest.exists()
    assert not (tmp_path / "secreto").exists()


def test_concurrent_source_change_aborts_without_output(v11_enabled, key, tmp_path):
    root = _sample_tree(tmp_path)
    target = root / "a.txt"
    called = {"n": 0}

    def hook(phase, item):
        if phase == "pre_read" and item.abs_path == target and called["n"] == 0:
            called["n"] += 1
            target.unlink()  # borrado determinista tras la enumeración

    with pytest.raises(AuthenticationError):
        FolderService().encrypt_folder(root, key, hook=hook)
    assert called["n"] == 1
    assert not (tmp_path / "origen.bvault").exists()
    assert list(tmp_path.glob(".blackvault-tmp-*")) == []


def test_tree_writer_cleans_staging_on_failure(v11_enabled, key, tmp_path):
    root = _sample_tree(tmp_path)
    container = FolderService().encrypt_folder(root, key)
    dest = tmp_path / "destino"

    def hook(phase, item):
        if phase == "pre_write":
            raise RuntimeError("fallo simulado durante la preparación")

    with pytest.raises(RuntimeError):
        FolderService().decrypt_folder(container, key, destination=dest, hook=hook)
    assert not dest.exists()
    assert list(tmp_path.glob(".blackvault-tree-*")) == []


def test_destination_exists_is_rejected_by_default_and_replace_is_explicit(
    v11_enabled, key, tmp_path,
):
    root = _sample_tree(tmp_path)
    container = FolderService().encrypt_folder(root, key)
    dest = tmp_path / "destino"
    dest.mkdir()
    (dest / "preexistente.txt").write_bytes(b"ANTIGUO")
    with pytest.raises(DestinationExistsError):
        FolderService().decrypt_folder(container, key, destination=dest)
    assert (dest / "preexistente.txt").read_bytes() == b"ANTIGUO"
    result = FolderService().decrypt_folder(container, key, destination=dest, replace=True)
    assert result == dest
    assert (dest / "a.txt").read_bytes() == (root / "a.txt").read_bytes()
    backups = list(tmp_path.glob("destino.backup-*"))
    assert len(backups) == 1 and (backups[0] / "preexistente.txt").read_bytes() == b"ANTIGUO"


def test_v1_and_v2_recognition_without_degradation(v11_enabled, key, tmp_path, v1_file, plain_file):
    plain = tmp_path / "plano.txt"
    plain.write_bytes(b"v1 sin degradar")
    v1 = v1_file
    before = v1.read_bytes()
    v1_result = VerificationService().verify_file(v1, key)
    assert v1_result.header.version == 1
    assert DecryptionService().decrypt_file(v1, key).read_bytes() == plain_file.read_bytes()
    assert v1.read_bytes() == before  # sin auto-conversión

    root = _sample_tree(tmp_path)
    v2 = FolderService().encrypt_folder(root, key)
    v2_result = VerificationService().verify_file(v2, key)
    assert v2_result.header.version == 2
    info = InfoService(KeyService(KeyStore(tmp_path / "ks"))).file_info(v2)
    assert info["version"] == 2 and info["mode"] == "folder-streaming"
    assert info["metadata_len"] == 0 and info["entry_count"] > 0
    assert info["chunk_count"] >= 1 and info["header_len"] == 78
    assert "nonce" not in {k.lower() for k in info}


def test_seeded_nonce_and_commit_tag_never_appear_in_logs(monkeypatch, key, tmp_path):
    from blackvault.logging.secure_logger import log_event
    seeded = b"\xde\xad\xbe\xef"
    monkeypatch.setattr(nonce_mod, "random_prefix", lambda: seeded)
    monkeypatch.setattr(settings, "STREAMING_APPROVED", True)
    monkeypatch.setenv("BLACKVAULT_NONCE_STATE_DIR", str(tmp_path / "nonce"))
    log_dir = tmp_path / "logs-semillas"
    monkeypatch.setenv("BLACKVAULT_LOG_DIR", str(log_dir))
    root = _sample_tree(tmp_path)
    container = FolderService().encrypt_folder(root, key)
    header = parse_header_v2(container.read_bytes()[:HEADER_LEN_V2])
    commit_tag = container.read_bytes()[-16:]
    FolderService().decrypt_folder(container, key, destination=tmp_path / "restored")
    secret = key.key
    text = (log_dir / "blackvault.log").read_text(encoding="utf-8")
    for value in (seeded + header.nonce[4:], commit_tag, secret):
        assert value.hex() not in text
        assert base64.b64encode(value).decode("ascii") not in text
    assert "encrypt_ok" in text and "decrypt_ok" in text


def test_h1_tampered_ciphertext_is_rejected_by_verification_service(v11_enabled, key, tmp_path):
    """H-1: [06] autentica TODAS las etiquetas; un byte de ciphertext basta para rechazar."""
    root = _sample_tree(tmp_path)
    container = FolderService().encrypt_folder(root, key)
    valid = VerificationService().verify_file(container, key)
    assert valid.valid is True
    assert "Integridad y autenticidad" in valid.message

    raw = bytearray(container.read_bytes())
    raw[HEADER_LEN_V2 + 12 + 5] ^= 0x01  # ciphertext del primer chunk (manifiesto)
    bad = tmp_path / "manipulado.bvault"
    bad.write_bytes(bytes(raw))

    with pytest.raises(AuthenticationError):
        verify_v2(bytes(raw), key.key, key.key_id)
    with pytest.raises(AuthenticationError):
        VerificationService().verify_file(bad, key)


def test_h4_barrier_blocks_before_walking_or_hashing(v11_enabled, key, tmp_path, monkeypatch):
    """H-4: con la barrera baja no se enumera ni se lee ninguna fuente."""
    from blackvault.services import folder_service as fs_mod
    monkeypatch.setattr(settings, "STREAMING_APPROVED", False)
    touched = []

    def forbidden(*args, **kwargs):
        touched.append("io")
        raise AssertionError("no debió acceder a fuentes con la barrera baja")

    monkeypatch.setattr(fs_mod, "walk_folder", forbidden)
    monkeypatch.setattr(fs_mod, "iter_source_chunks", forbidden)
    root = _sample_tree(tmp_path)
    with pytest.raises(StreamingNotApprovedError):
        FolderService().encrypt_folder(root, key, hook=forbidden)
    assert touched == []


def test_h5_disk_usage_error_fails_closed(v11_enabled, key, tmp_path, monkeypatch):
    """H-5: si no se puede determinar el espacio, se aborta (fail-closed)."""
    import shutil
    root = _sample_tree(tmp_path)

    def boom(path):
        raise OSError("espacio no disponible")

    monkeypatch.setattr(shutil, "disk_usage", boom)
    with pytest.raises(InsufficientSpaceError) as excinfo:
        FolderService().encrypt_folder(root, key)
    assert "no se pudo determinar el espacio libre" in str(excinfo.value)
    assert "Formato o cota" not in str(excinfo.value)
    assert not (tmp_path / "origen.bvault").exists()


def test_cli_menu_exposes_folder_options_and_never_imports_core(cli_env):
    proc = subprocess.run(
        [sys.executable, "-m", "blackvault"], input="00\n",
        capture_output=True, text=True, env=cli_env, cwd=ROOT, timeout=30,
    )
    assert proc.returncode == 0, proc.stderr
    assert "[10] Encrypt Folder" in proc.stdout
    assert "[11] Decrypt Folder" in proc.stdout
    for source in (ROOT / "src" / "blackvault" / "cli").rglob("*.py"):
        text = source.read_text(encoding="utf-8")
        assert "cryptography" not in text
        assert "from ..core" not in text and "from ...core" not in text
