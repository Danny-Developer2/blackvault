"""Colores, progreso, separadores y degradación ANSI (SPEC §14)."""
import os
import sys

from rich.console import Console
from rich.panel import Panel
from rich.progress import BarColumn, Progress, SpinnerColumn, TextColumn, TimeElapsedColumn

from ..config import settings

PLAIN = bool(os.environ.get("NO_COLOR")) or not sys.stdout.isatty()
CONSOLE = Console(no_color=PLAIN, force_terminal=False)


def line(text: str = "") -> None:
    CONSOLE.print(text)


def info(text: str) -> None:
    CONSOLE.print(f"[bold cyan][i][/] {text}")


def success(text: str) -> None:
    CONSOLE.print(f"[bold green][OK][/] {text}")


def warning(text: str) -> None:
    CONSOLE.print(f"[bold red][WARN][/] {text}")


def error(text: str) -> None:
    CONSOLE.print(f"[bold white on red][ERROR][/] {text}")


def separator() -> None:
    CONSOLE.print("─" * 64, style="cyan")


def panel(content: str, title: str) -> None:
    CONSOLE.print(Panel.fit(content, title=title, border_style="cyan"))


def progress_run(label: str, work):
    """Indicador de progreso discreto; no bloquea la entrada."""
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TimeElapsedColumn(),
        console=CONSOLE,
        transient=True,
    ) as progress:
        progress.add_task(label, total=None)
        return work()


def pause() -> None:
    if sys.stdin.isatty():
        try:
            CONSOLE.input("[dim]Pulsa Enter para continuar...[/]")
        except (EOFError, KeyboardInterrupt):
            pass
