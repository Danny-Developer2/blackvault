"""Banner ASCII literal del BRIEF §3 / SPEC §14 y panel de estado."""
from ..config import settings
from .renderer import CONSOLE, panel

ASCII_BANNER = (
    "██████╗ ██╗      █████╗  ██████╗██╗  ██╗\n"
    "██╔══██╗██║     ██╔══██╗██╔════╝██║ ██╔╝\n"
    "██████╔╝██║     ███████║██║     █████╔╝\n"
    "██╔══██╗██║     ██╔══██║██║     ██╔═██╗\n"
    "██████╔╝███████╗██║  ██║╚██████╗██║  ██╗\n"
    "╚═════╝ ╚══════╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝\n"
    "\n"
    "             BLACKVAULT SECURITY TOOL\n"
    "                 FILE ENCRYPTION SYSTEM"
)


def show_banner() -> None:
    CONSOLE.print(ASCII_BANNER, style="bold cyan")
    status = (
        f"Versión {settings.VERSION}  ·  Formato .enc v{settings.FORMAT_VERSION}  ·  "
        f"{settings.ALGORITHM}\n"
        f"Almacén de claves: {settings.get_keystore_dir()}\n"
        "Streaming: PENDIENTE DE REVISIÓN DE SEGURIDAD (no implementado)"
    )
    panel(status, "SYSTEM STATUS")
