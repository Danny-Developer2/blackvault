"""v1.2 C-1/C-2/C-3/C-6: cota, guarda compartida y mensajes de espacio."""
import shutil
from pathlib import Path
from types import SimpleNamespace

import pytest

from blackvault.config import settings
from blackvault.errors.exceptions import (
    InsufficientSpaceError,
    InvalidSpaceFactorError,
)
from blackvault.files.paths import (
    output_path_for_decrypt,
    output_path_for_encrypt,
    output_path_for_folder_decrypt,
)
from blackvault.files.space import ensure_free_space, validate_space_factor
from blackvault.services.encryption_service import EncryptionService


def test_v12_default_quota_is_8_gib_and_space_factor_is_2():
    assert settings.STREAM_MAX_FILE_SIZE == 8 * 1024 ** 3
    assert settings.SPACE_FACTOR_DEFAULT == 2.0
    assert settings.SPACE_FACTOR_MIN == 1.0
    assert settings.SPACE_MARGIN_BYTES == 64 * 1024 * 1024


def test_ensure_free_space_uses_factor_plus_margin(tmp_path, monkeypatch):
    monkeypatch.setattr(shutil, "disk_usage", lambda _: SimpleNamespace(free=10 ** 9))
    required = ensure_free_space(tmp_path / "x.bvault", 1000, factor=1.5)
    assert required == 1500 + settings.SPACE_MARGIN_BYTES


def test_insufficient_space_message_is_exact(tmp_path, monkeypatch):
    monkeypatch.setattr(shutil, "disk_usage", lambda _: SimpleNamespace(free=100))
    with pytest.raises(InsufficientSpaceError) as excinfo:
        ensure_free_space(tmp_path / "x.bvault", 1000, factor=1.0)
    required = 1000 + settings.SPACE_MARGIN_BYTES
    expected = (
        f"Espacio insuficiente: se requieren {required} bytes "
        f"(≈{required / 2 ** 30:.2f} GiB, factor actual F=1.0), "
        f"hay 100 bytes libres (≈{100 / 2 ** 30:.2f} GiB) en {tmp_path}. "
        f"Libere al menos {required - 100} bytes o elija otro destino. "
        "No se realizó ninguna operación."
    )
    assert str(excinfo.value) == expected
    assert "Formato o cota" not in expected
    assert "Clave incorrecta" not in expected


def test_disk_usage_oserror_variant_has_no_invented_figures(tmp_path, monkeypatch):
    def boom(_):
        raise OSError("disk_usage simulado")

    monkeypatch.setattr(shutil, "disk_usage", boom)
    with pytest.raises(InsufficientSpaceError) as excinfo:
        ensure_free_space(tmp_path / "x.bvault", 2_000_000_000, factor=2.0)
    expected = (
        f"Espacio insuficiente: no se pudo determinar el espacio libre en "
        f"{tmp_path} (factor actual F=2.0). No se realizó ninguna operación."
    )
    assert str(excinfo.value) == expected
    assert "bytes" not in expected and "GiB" not in expected


def test_factor_one_is_accepted_and_keeps_the_margin(tmp_path, monkeypatch):
    monkeypatch.setattr(shutil, "disk_usage", lambda _: SimpleNamespace(free=10 ** 9))
    assert validate_space_factor(1.0) == 1.0
    assert ensure_free_space(tmp_path / "x.bvault", 512, factor=1.0) == 512 + 64 * 1024 ** 2


@pytest.mark.parametrize("bad", [0.9, 0.0, -1.0, float("nan"), float("inf"), "abc"])
def test_factor_below_one_or_invalid_is_rejected(tmp_path, bad):
    with pytest.raises(InvalidSpaceFactorError) as excinfo:
        ensure_free_space(tmp_path / "x.bvault", 10, factor=bad)
    assert "riesgo de fallo" in str(excinfo.value)


def test_bad_factor_is_rejected_before_any_read_or_temp(tmp_path, monkeypatch, plain_file, key):
    import blackvault.services.encryption_service as svc

    monkeypatch.setenv("BLACKVAULT_SPACE_FACTOR", "0.9")
    monkeypatch.setenv("BLACKVAULT_NONCE_STATE_DIR", str(tmp_path / "nonce"))

    def forbidden(*_args, **_kwargs):
        raise AssertionError("no debió leer ni validar la fuente con factor < 1.0")

    monkeypatch.setattr(svc, "validate_input_file", forbidden)
    with pytest.raises(InvalidSpaceFactorError):
        EncryptionService().encrypt_file(plain_file, key)
    assert list(tmp_path.glob(".blackvault-tmp-*")) == []
    assert not plain_file.with_name(plain_file.name + ".bvault").exists()


def test_space_guard_runs_before_creating_any_temp(tmp_path, monkeypatch, plain_file, key):
    monkeypatch.setenv("BLACKVAULT_SPACE_FACTOR", "2.0")
    monkeypatch.setenv("BLACKVAULT_NONCE_STATE_DIR", str(tmp_path / "nonce"))
    monkeypatch.setattr(shutil, "disk_usage", lambda _: SimpleNamespace(free=1))
    with pytest.raises(InsufficientSpaceError) as excinfo:
        EncryptionService().encrypt_file(plain_file, key)
    assert "Libere al menos" in str(excinfo.value)
    assert list(plain_file.parent.glob(".blackvault-tmp-*")) == []
    assert not plain_file.with_name(plain_file.name + ".bvault").exists()


def test_output_suffixes_are_distinct_and_deterministic(tmp_path):
    source = tmp_path / "x.bvault"
    v1 = tmp_path / "x.enc"
    assert output_path_for_encrypt(tmp_path / "x.dat") == tmp_path / "x.dat.bvault"
    assert output_path_for_decrypt(v1) == tmp_path / "x.dec"
    assert output_path_for_decrypt(source) == tmp_path / "x_file.dec"
    assert output_path_for_folder_decrypt(source) == tmp_path / "x_restored"
    assert output_path_for_decrypt(source) != output_path_for_folder_decrypt(source)


def test_space_guard_is_a_single_shared_implementation():
    from blackvault.services import decryption_service, encryption_service, folder_service

    assert encryption_service.ensure_free_space is ensure_free_space
    assert decryption_service.ensure_free_space is ensure_free_space
    assert folder_service.ensure_free_space is ensure_free_space
    sources = (Path(__file__).resolve().parents[2] / "src" / "blackvault").rglob("*.py")
    offenders = [
        str(path) for path in sources
        if path.name != "space.py" and "disk_usage(" in path.read_text(encoding="utf-8")
    ]
    assert offenders == []
