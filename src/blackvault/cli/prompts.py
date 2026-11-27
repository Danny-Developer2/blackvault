"""Entradas y confirmaciones de la interfaz."""
from .renderer import CONSOLE, warning


def ask(label: str) -> str:
    try:
        return CONSOLE.input(f"[bold cyan]›[/] {label}: ").strip()
    except (EOFError, KeyboardInterrupt):
        return ""


def confirm(label: str) -> bool:
    return ask(f"{label} [s/N]").lower() in ("s", "si", "sí", "y", "yes")


def warn_before_encrypt() -> None:
    warning(
        "Antes de cifrar: el archivo original NO se modifica ni se elimina; "
        "guarde su clave fuera de este equipo o no podrá recuperar el contenido."
    )
