"""H-2 / QA-01: escalado de memoria REAL con streaming de chunks.

Compara 16 MiB contra 64 MiB con el MISMO ``chunk_size``. Cada volumen se mide
en un SUBPROCESO LIMPIO para que ``ru_maxrss`` (pico del proceso) no arrastre
el pico de la medición anterior. Se registra el RSS observado, no un valor
supuesto. La barrera se conmuta SOLO en memoria del subproceso.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

_WORKER = r'''
import json, os, resource, sys
from pathlib import Path

src_root, size_mb, chunk_size, base = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), Path(sys.argv[4])
os.environ["BLACKVAULT_NONCE_STATE_DIR"] = str(base / "nonce-state")
os.environ["BLACKVAULT_LOG_DIR"] = str(base / "logs")
sys.path.insert(0, src_root)
from blackvault.config import settings
settings.STREAMING_APPROVED = True   # conmutación SOLO en memoria del subproceso
from blackvault.keys.key import KeyMaterial
from blackvault.services.folder_service import FolderService

source = base / "origen"
source.mkdir(parents=True)
target = source / "gran.bin"
block = b"x" * (1024 * 1024)
with target.open("wb") as handle:
    for _ in range(size_mb):
        handle.write(block)

key = KeyMaterial.generate()
container = FolderService().encrypt_folder(source, key, chunk_size=chunk_size)
dest = base / "restaurado"
FolderService().decrypt_folder(container, key, destination=dest, chunk_size=chunk_size)
assert (dest / "gran.bin").stat().st_size == size_mb * 1024 * 1024

peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
if sys.platform != "darwin":          # macOS: bytes; Linux: KiB
    peak *= 1024
print(json.dumps({"size_mb": size_mb, "chunk_size_mb": chunk_size,
                  "peak_rss_bytes": peak}))
'''


def _measure(size_mb: int, chunk_size: int, base: Path) -> dict:
    proc = subprocess.run(
        [sys.executable, "-c", _WORKER, str(ROOT / "src"), str(size_mb),
         str(chunk_size), str(base)],
        capture_output=True, text=True, timeout=300, cwd=ROOT,
    )
    assert proc.returncode == 0, f"worker falló: {proc.stdout}\n{proc.stderr}"
    return json.loads(proc.stdout.strip().splitlines()[-1])


def test_peak_rss_does_not_grow_linearly_with_volume(tmp_path):
    """H-2/QA-01: 16 MiB vs 64 MiB con chunk_size = 1 MiB."""
    chunk_size = 1 * 1024 * 1024
    small = _measure(16, chunk_size, tmp_path / "small")
    large = _measure(64, chunk_size, tmp_path / "large")
    growth = large["peak_rss_bytes"] - small["peak_rss_bytes"]
    print(
        "\n[MEDICIÓN RSS REAL] 16 MiB: "
        f"{small['peak_rss_bytes'] / 1024 / 1024:.1f} MiB | "
        f"64 MiB: {large['peak_rss_bytes'] / 1024 / 1024:.1f} MiB | "
        f"delta: {growth / 1024 / 1024:.1f} MiB "
        f"(volumen x4, chunk_size={chunk_size // (1024 * 1024)} MiB)"
    )
    # El volumen crece 48 MiB; con materialización previa el pico crecería
    # linealmente (~48 MiB o más). Con streaming real el incremento es pequeño.
    assert growth < 16 * 1024 * 1024, (
        f"crecimiento de RSS {growth / 1024 / 1024:.1f} MiB sugiere "
        "materialización del volumen (crecimiento lineal)"
    )
    assert large["peak_rss_bytes"] < 320 * 1024 * 1024
