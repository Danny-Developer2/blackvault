"""Bucle principal y despacho de las opciones 00-09."""
import sys
from dataclasses import dataclass

from ..errors.exceptions import BlackVaultError
from ..logging.secure_logger import log_event
from ..services.decryption_service import DecryptionService
from ..services.encryption_service import EncryptionService
from ..services.folder_service import FolderService
from ..services.info_service import InfoService
from ..services.key_service import KeyService
from ..services.verification_service import VerificationService
from . import banner, prompts, renderer
from .commands import decrypt, encrypt, exit as exit_cmd, export_key, file_info
from .commands import decrypt_folder, encrypt_folder
from .commands import generate_key, import_key, key_info, settings as settings_cmd, verify

MENU_ITEMS = [
    ("01", "Encrypt File"),
    ("02", "Decrypt File"),
    ("03", "Generate Encryption Key"),
    ("04", "Import Encryption Key"),
    ("05", "Export / Backup Key"),
    ("06", "Verify Encrypted File"),
    ("07", "File Information"),
    ("08", "Key Information"),
    ("09", "Security Configuration"),
    ("10", "Encrypt Folder (.bvault)"),
    ("11", "Decrypt Folder (.bvault)"),
    ("00", "Exit"),
]


@dataclass
class AppContext:
    key_service: KeyService
    encryption: EncryptionService
    decryption: DecryptionService
    verification: VerificationService
    info: InfoService
    folder: FolderService


COMMANDS = {
    "01": encrypt.run,
    "02": decrypt.run,
    "03": generate_key.run,
    "04": import_key.run,
    "05": export_key.run,
    "06": verify.run,
    "07": file_info.run,
    "08": key_info.run,
    "09": settings_cmd.run,
    "10": encrypt_folder.run,
    "11": decrypt_folder.run,
    "00": exit_cmd.run,
}


def build_context() -> AppContext:
    key_service = KeyService.with_default_store()
    return AppContext(
        key_service=key_service,
        encryption=EncryptionService(),
        decryption=DecryptionService(),
        verification=VerificationService(),
        info=InfoService(key_service),
        folder=FolderService(),
    )


def main() -> int:
    banner.show_banner()
    ctx = build_context()
    while True:
        renderer.separator()
        renderer.line("[bold white]MENÚ PRINCIPAL[/]")
        for number, label in MENU_ITEMS:
            renderer.line(f"  [{number}] {label}")
        renderer.separator()
        choice = prompts.ask("Seleccione una opción [00-11]")
        if not choice:
            if not sys.stdin.isatty():
                break
            renderer.warning("Debe seleccionar una opción del menú.")
            continue
        if choice == "00":
            COMMANDS["00"](ctx)
            break
        handler = COMMANDS.get(choice)
        if handler is None:
            renderer.error("Opción no reconocida. Introduzca un valor entre 00 y 11.")
            continue
        try:
            handler(ctx)
        except BlackVaultError as exc:
            renderer.error(str(exc))
            log_event("operation_rejected", detail=type(exc).__name__)
        except (KeyboardInterrupt, EOFError):
            renderer.warning("Operación interrumpida por el usuario.")
            break
        except Exception:
            renderer.error("Error interno de la operación; consulte el registro seguro.")
            log_event("internal_error")
        renderer.pause()
    return 0
