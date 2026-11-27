"""v1.2 RSS real con el entrypoint NO interactivo y archivo >2 GiB (CA-V12-16).

Se mide con ``python -m blackvault.bench --hook bv_v12_measure``; el hook se
inyecta en SERVICIOS, nunca en ``core/``. Nunca se abre el menú interactivo.
"""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
MIB = 1024 * 1024
CHUNK = 4 * MIB
RSS_LIMIT = 4 * CHUNK + 64 * MIB  # RNF-V12-01


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(4 * MIB), b""):
            digest.update(block)
    return digest.hexdigest()


def _bench(base: Path, args: list[str], timeout=900) -> dict:
    env = os.environ.copy()
    env.update({
        "PYTHONPATH": str(ROOT / "src"),
        "BLACKVAULT_KEYSTORE": str(base / "keys"),
        "BLACKVAULT_LOG_DIR": str(base / "logs"),
        "BLACKVAULT_NONCE_STATE_DIR": str(base / "nonce"),
        "BLACKVAULT_SPACE_FACTOR": "2.0",
        "NO_COLOR": "1",
    })
    proc = subprocess.run(
        [sys.executable, "-m", "blackvault.bench", *args],
        capture_output=True, text=True, env=env, cwd=ROOT, timeout=timeout,
    )
    assert proc.returncode == 0, f"{proc.stderr}\n{proc.stdout[-4000:]}"
    return json.loads(proc.stdout.strip().splitlines()[-1])


def _run_roundtrip(tmp_path, name: str, size: int, *, sparse=False) -> dict:
    base = tmp_path / name
    base.mkdir(parents=True)
    source = base / f"{name}.bin"
    if sparse:
        with source.open("wb") as handle:
            handle.truncate(size)  # archivo disperso: 2.1 GiB sin llenar disco
    else:
        block = bytes((i * 7 + 11) % 256 for i in range(MIB))
        remaining = size
        with source.open("wb") as handle:
            while remaining >= MIB:
                handle.write(block)
                remaining -= MIB
            if remaining:
                handle.write(block[:remaining])
    before = _sha256(source)
    container = base / f"{name}.bvault"
    recovered = base / f"{name}-recuperado.dec"

    encrypted = _bench(base, [
        "--op", "encrypt", "--input", str(source), "--output", str(container),
        "--keystore", str(base / "keys"), "--hook", "bv_v12_measure",
        "--chunk-size", str(CHUNK),
    ])
    assert encrypted["version"] is None  # Path: versión se comprueba en verify
    verified = _bench(base, [
        "--op", "verify", "--input", str(container),
        "--keystore", str(base / "keys"), "--hook", "bv_v12_measure",
    ])
    assert verified["version"] == 2
    decrypted = _bench(base, [
        "--op", "decrypt", "--input", str(container), "--output", str(recovered),
        "--keystore", str(base / "keys"), "--hook", "bv_v12_measure",
    ])
    assert decrypted["result"] == str(recovered)
    assert _sha256(recovered) == before
    peaks = {
        op: payload["peak_rss_bytes"]
        for op, payload in (("encrypt", encrypted), ("verify", verified),
                            ("decrypt", decrypted))
    }
    assert all(value is not None for value in peaks.values())
    assert all(value <= RSS_LIMIT for value in peaks.values()), (
        f"RSS observada {peaks} supera el umbral {RSS_LIMIT}"
    )
    assert list(base.glob(".blackvault-tmp-*")) == []
    return peaks


def test_200_mib_via_bench_hash_and_flat_rss(tmp_path):
    peaks = _run_roundtrip(tmp_path, "200m", 200 * MIB)
    print("\n[RSS v1.2 200 MiB]", peaks, "umbral", RSS_LIMIT)


def test_over_2_gib_via_bench_hash_and_flat_rss(tmp_path):
    """CA-V12-16: >2 GiB ya no se rechaza por la cota heredada de 2 GiB."""
    peaks = _run_roundtrip(tmp_path, "2g1", int(2.1 * 1024 ** 3), sparse=True)
    print("\n[RSS v1.2 >2 GiB]", peaks, "umbral", RSS_LIMIT)
