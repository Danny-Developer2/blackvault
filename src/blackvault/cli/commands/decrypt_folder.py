"""[11] Decrypt Folder — adaptador delgado; solo llama a servicios."""
from ...errors.exceptions import DestinationExistsError
from .. import prompts, renderer
from . import choose_key


def run(ctx) -> None:
    source = prompts.ask("Ruta del contenedor .bvault a restaurar")
    if not source:
        renderer.warning("No se indicó ninguna ruta.")
        return
    key = choose_key(ctx, allow_generate=False)
    if key is None:
        return
    try:
        output = renderer.progress_run(
            "Verificando chunks y restaurando árbol...",
            lambda: ctx.folder.decrypt_folder(source, key, replace=False),
        )
    except DestinationExistsError:
        renderer.warning(
            "El destino ya existe. La promoción atómica solo es válida con destino "
            "inexistente: la vía alternativa respalda el destino y lo promueve en DOS "
            "PASOS, NO atómicos ante un crash. Ventana: desde que se mueve el destino "
            "antiguo hasta que se completa la promoción."
        )
        if not prompts.confirm("¿Aceptar la vía no atómica con respaldo previo?"):
            renderer.warning("Operación cancelada; el destino existente se conserva.")
            return
        output = renderer.progress_run(
            "Verificando chunks y restaurando árbol (vía no atómica)...",
            lambda: ctx.folder.decrypt_folder(source, key, replace=True),
        )
    renderer.success(f"Carpeta restaurada y verificada: {output}")
