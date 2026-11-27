"""[05] Export / Backup Key."""
from ...errors.exceptions import OverwriteError
from .. import prompts, renderer
from . import choose_key


def run(ctx) -> None:
    key = choose_key(ctx, allow_generate=False)
    if key is None:
        return
    destination = prompts.ask("Ruta de destino del respaldo")
    if not destination:
        renderer.warning("No se indicó ruta de destino.")
        return
    renderer.warning(
        "ADVERTENCIA: el respaldo contiene material de clave en Base64. "
        "Guárdelo en un medio seguro; perderlo implica no poder recuperar los archivos."
    )
    try:
        path = ctx.key_service.export_key(key, destination, overwrite=False)
    except OverwriteError:
        if not prompts.confirm("El respaldo ya existe. ¿Sobrescribirlo explícitamente?"):
            renderer.warning("Operación cancelada; el respaldo existente se conserva.")
            return
        path = ctx.key_service.export_key(key, destination, overwrite=True)
    renderer.success(f"Respaldo exportado: {path}")
