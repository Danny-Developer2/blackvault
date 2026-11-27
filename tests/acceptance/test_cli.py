"""Verificación de la CLI y regla dura: la CLI no implementa cripto ni toca capas internas."""
import ast
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

MENU_NAMES = [
    "[01] Encrypt File",
    "[02] Decrypt File",
    "[03] Generate Encryption Key",
    "[04] Import Encryption Key",
    "[05] Export / Backup Key",
    "[06] Verify Encrypted File",
    "[07] File Information",
    "[08] Key Information",
    "[09] Security Configuration",
    "[00] Exit",
]


def run_cli(cli_env, stdin: str):
    return subprocess.run(
        [sys.executable, "-m", "blackvault"],
        input=stdin, capture_output=True, text=True, env=cli_env, cwd=ROOT, timeout=30,
    )


def test_cli_shows_literal_banner_status_and_menu(cli_env):
    proc = run_cli(cli_env, "00\n")
    assert proc.returncode == 0, proc.stderr
    assert "BLACKVAULT SECURITY TOOL" in proc.stdout
    assert "FILE ENCRYPTION SYSTEM" in proc.stdout
    assert "SYSTEM STATUS" in proc.stdout
    for name in MENU_NAMES:
        assert name in proc.stdout, name


def test_cli_option_09_reports_security_configuration(cli_env):
    proc = run_cli(cli_env, "09\n00\n")
    assert proc.returncode == 0, proc.stderr
    assert "SECURITY CONFIGURATION" in proc.stdout
    assert "NO DISPONIBLE EN V1" in proc.stdout
    assert "no implementado" in proc.stdout


def test_cli_option_03_warns_before_exposing_key(cli_env):
    proc = run_cli(cli_env, "03\n00\n")
    assert proc.returncode == 0, proc.stderr
    assert "ADVERTENCIA DE EXPOSICIÓN" in proc.stdout
    assert "Clave Base64" in proc.stdout


def test_cli_overwrite_confirmation_declined_preserves_destination(cli_env, tmp_path):
    source = tmp_path / "documento.txt"
    source.write_text("contenido original", encoding="utf-8")
    destination = tmp_path / "documento.txt.enc"
    destination.write_bytes(b"ARCHIVO PREEXISTENTE")
    proc = run_cli(cli_env, f"01\n{source}\n\ns\nn\n00\n")
    assert proc.returncode == 0, proc.stderr
    assert "Operación cancelada" in proc.stdout
    assert destination.read_bytes() == b"ARCHIVO PREEXISTENTE"
    assert "Cifrado completado" not in proc.stdout


def test_cli_overwrite_confirmation_accepted_replaces_destination(cli_env, tmp_path):
    source = tmp_path / "documento.txt"
    source.write_text("contenido original", encoding="utf-8")
    destination = tmp_path / "documento.txt.enc"
    destination.write_bytes(b"ARCHIVO PREEXISTENTE")
    proc = run_cli(cli_env, f"01\n{source}\n\ns\ns\n00\n")
    assert proc.returncode == 0, proc.stderr
    assert "Cifrado completado" in proc.stdout
    assert destination.read_bytes() != b"ARCHIVO PREEXISTENTE"


def test_cli_export_confirmation_declined_preserves_existing_backup(cli_env, tmp_path):
    """S-01 (a): sin confirmación, el respaldo preexistente queda intacto."""
    destination = tmp_path / "respaldo.json"
    destination.write_bytes(b"RESPALDO PREEXISTENTE")
    proc = run_cli(cli_env, f"03\n05\n\n{destination}\nn\n00\n")
    assert proc.returncode == 0, proc.stderr
    assert "Operación cancelada" in proc.stdout
    assert "Respaldo exportado" not in proc.stdout
    assert destination.read_bytes() == b"RESPALDO PREEXISTENTE"


def test_cli_export_confirmation_accepted_replaces_existing_backup(cli_env, tmp_path):
    """S-01 (b): con confirmación explícita, el respaldo se reemplaza."""
    destination = tmp_path / "respaldo.json"
    destination.write_bytes(b"RESPALDO PREEXISTENTE")
    proc = run_cli(cli_env, f"03\n05\n\n{destination}\ns\n00\n")
    assert proc.returncode == 0, proc.stderr
    assert "Respaldo exportado" in proc.stdout
    replaced = destination.read_bytes()
    assert replaced != b"RESPALDO PREEXISTENTE"
    assert b"blackvault-key" in replaced


def test_cli_never_imports_crypto_or_core():
    cli_dir = ROOT / "src" / "blackvault" / "cli"
    forbidden_layers = {"keys", "files", "integrity", "core"}
    for source in cli_dir.rglob("*.py"):
        text = source.read_text(encoding="utf-8")
        assert "cryptography" not in text, source
        assert "AESGCM" not in text, source
        assert "from ..core" not in text, source
        assert "from ...core" not in text, source
        assert "import core" not in text, source
        # H-05: la comprobación estática se amplía a TODAS las capas internas.
        tree = ast.parse(text, filename=str(source))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                module = node.module or ""
                parts = module.split(".")
                absolute_bad = (
                    len(parts) > 1 and parts[0] == "blackvault" and parts[1] in forbidden_layers
                )
                relative_bad = bool(node.level) and parts and parts[0] in forbidden_layers
                assert not (absolute_bad or relative_bad), (source, module)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    parts = alias.name.split(".")
                    assert not (
                        len(parts) > 1 and parts[0] == "blackvault" and parts[1] in forbidden_layers
                    ), (source, alias.name)
