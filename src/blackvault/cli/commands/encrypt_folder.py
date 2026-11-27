"""[10] Encrypt Folder — adaptador delgado; solo llama a servicios."""
from ...errors.exceptions import OverwriteError
from .. import prompts, renderer
from . import choose_key


def run(ctx) -> None:
    source = prompts.ask("Ruta de la carpeta a cifrar (.bvault)")
    if not source:
        renderer.warning("No se indicó ninguna ruta.")
        return
    key = choose_key(ctx, allow_generate=True)
    if key is None:
        return
    prompts.warn_before_encrypt()
    renderer.warning(
        "Política de instantánea: los archivos añadidos después de enumerar NO se "
        "incluyen; si un archivo desaparece, se renombra o se modifica, la operación "
        "aborta sin generar salida."
    )
    if not prompts.confirm("¿Continuar con el cifrado de la carpeta?"):
        renderer.warning("Cifrado cancelado por el usuario.")
        return
    try:
        output = renderer.progress_run(
            "Cifrando carpeta (streaming autenticado)...",
            lambda: ctx.folder.encrypt_folder(source, key, overwrite=False),
        )
    except OverwriteError:
        if not prompts.confirm("El contenedor ya existe. ¿Sobrescribirlo explícitamente?"):
            renderer.warning("Operación cancelada; el contenedor existente se conserva.")
            return
        output = renderer.progress_run(
            "Cifrando carpeta (streaming autenticado)...",
            lambda: ctx.folder.encrypt_folder(source, key, overwrite=True),
        )
    renderer.success(f"Carpeta cifrada en el contenedor: {output}")
    renderer.info(f"ID de clave asociado: {key.key_id.hex()}")
