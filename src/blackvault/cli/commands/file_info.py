"""[07] File Information (sin descifrar contenido)."""
from .. import prompts, renderer


def run(ctx) -> None:
    source = prompts.ask("Ruta del archivo .enc o contenedor .bvault")
    if not source:
        renderer.warning("No se indicó ninguna ruta.")
        return
    data = ctx.info.file_info(source)
    renderer.line("")
    renderer.panel(
        "\n".join(
            f"{k}: {v}" for k, v in data.items()
        ),
        "ENCRYPTED FILE INFO",
    )
