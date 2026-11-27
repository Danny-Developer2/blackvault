"""Fixtures sintéticas: sin claves ni secretos reales.

Cada prueba usa su propio directorio de logs (H-13/H-15) y pytest escribe
evidencia individual por caso en ``tests/evidence/<SO>/`` (H-09).
"""
import hashlib
import json
import os
import platform
import re
import sys
from importlib import metadata
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from blackvault import core  # noqa: E402
from blackvault.keys.key import KeyMaterial  # noqa: E402
from blackvault.keys.store import KeyStore  # noqa: E402
from blackvault.services.encryption_service import EncryptionService  # noqa: E402
from blackvault.integrity.format import build_header  # noqa: E402

_EVIDENCE_DIR = None


@pytest.fixture(autouse=True)
def isolate_logs(tmp_path, monkeypatch):
    """Ninguna prueba escribe en logs/blackvault.log del repositorio."""
    monkeypatch.setenv("BLACKVAULT_LOG_DIR", str(tmp_path / "logs"))
    yield


def pytest_configure(config):
    global _EVIDENCE_DIR
    _EVIDENCE_DIR = ROOT / "tests" / "evidence" / platform.system().lower()
    _EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    versions = {}
    for package in ("cryptography", "rich", "pytest", "PyNaCl"):
        try:
            versions[package] = metadata.version(package)
        except metadata.PackageNotFoundError:
            versions[package] = "no instalada"
    environment = {
        "command": ".venv/bin/python -m pytest -q",
        "os": platform.platform(),
        "python": platform.python_version(),
        "dependencies": versions,
    }
    (_EVIDENCE_DIR / "environment.json").write_text(
        json.dumps(environment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def pytest_runtest_logreport(report):
    if _EVIDENCE_DIR is None:
        return
    if report.when != "call" and not (report.when == "setup" and report.skipped):
        return
    outcome = "passed" if report.passed else "skipped" if report.skipped else "failed"
    slug = re.sub(r"[^A-Za-z0-9_.-]+", "_", report.nodeid)
    case_dir = _EVIDENCE_DIR / slug
    case_dir.mkdir(parents=True, exist_ok=True)
    evidence = {
        "case": report.nodeid,
        "command": ".venv/bin/python -m pytest -q",
        "stdin": "",
        "outcome": outcome,
        "exit_code": 0 if outcome in ("passed", "skipped") else 1,
        "duration_seconds": round(getattr(report, "duration", 0.0), 4),
        "environment": str(_EVIDENCE_DIR / "environment.json"),
    }
    (case_dir / "evidence.json").write_text(
        json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (case_dir / "stdout.txt").write_text(getattr(report, "capstdout", "") or "", encoding="utf-8")
    (case_dir / "stderr.txt").write_text(getattr(report, "capstderr", "") or "", encoding="utf-8")
    (case_dir / "exit_code.txt").write_text(str(evidence["exit_code"]) + "\n", encoding="utf-8")


@pytest.fixture
def key() -> KeyMaterial:
    return KeyMaterial.generate()


@pytest.fixture
def other_key() -> KeyMaterial:
    return KeyMaterial.generate()


@pytest.fixture
def keystore(tmp_path) -> KeyStore:
    return KeyStore(tmp_path / "keys")


@pytest.fixture
def plain_file(tmp_path) -> Path:
    path = tmp_path / "documento.txt"
    path.write_bytes(("BLACKVAULT — prueba sintética\n".encode("utf-8") + b"\x00\xff") * 32)
    return path


def write_v1_file(path: Path, key: KeyMaterial) -> Path:
    """Escribe un `.enc` v1 auténtico con el analizador v1 separado.

    [01] produce v2 desde v1.2; esta ayuda de prueba mantiene cubierta la
    lectura de `.enc` v1 sin introducir una vía v1 en el producto.
    """
    data = path.read_bytes()
    header = build_header(key.key_id, core.nonce.new_nonce(), len(data))
    blob = header.raw + core.aead.encrypt(key.key, header.nonce, data, header.raw)
    target = path.with_name(path.name + ".enc")
    target.write_bytes(blob)
    return target


@pytest.fixture
def enc_file(plain_file, key) -> Path:
    return write_v1_file(plain_file, key)


@pytest.fixture
def v1_file(plain_file, key) -> Path:
    return write_v1_file(plain_file, key)


@pytest.fixture
def sha256():
    def _hash(data: bytes) -> str:
        return hashlib.sha256(data).hexdigest()
    return _hash


@pytest.fixture
def cli_env(tmp_path):
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    env["BLACKVAULT_KEYSTORE"] = str(tmp_path / "cli-keys")
    env["BLACKVAULT_LOG_DIR"] = str(tmp_path / "cli-logs")
    env["NO_COLOR"] = "1"
    return env


@pytest.fixture
def v11_enabled(monkeypatch, tmp_path):
    """Activa la barrera SOLO en memoria (nunca en el producto) para v1.1."""
    from blackvault.config import settings
    monkeypatch.setattr(settings, "STREAMING_APPROVED", True)
    monkeypatch.setenv("BLACKVAULT_NONCE_STATE_DIR", str(tmp_path / "nonce-state"))
    return settings
