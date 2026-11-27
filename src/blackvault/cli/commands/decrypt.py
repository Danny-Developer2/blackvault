"""[02] Decrypt File."""
from ...errors.exceptions import OverwriteError
from .. import prompts, renderer
from . import choose_key


def run(ctx) -> None:
    source = prompts.ask("Ruta del archivo .enc v1 o contenedor .bvault v2 a descifrar")
    if not source:
        renderer.warning("No se indicó ninguna ruta.")
        return
    key = choose_key(ctx, allow_generate=False)
    if key is None:
        return
    try:
        output = renderer.progress_run(
            "Verificando etiqueta y descifrando...",
            lambda: ctx.decryption.decrypt_file(source, key, overwrite=False),
        )
    except OverwriteError:
        if not prompts.confirm("El destino ya existe. ¿Sobrescribirlo explícitamente?"):
            renderer.warning("Operación cancelada; el archivo existente se conserva.")
            return
        output = renderer.progress_run(
            "Verificando etiqueta y descifrando...",
            lambda: ctx.decryption.decrypt_file(source, key, overwrite=True),
        )
    renderer.success(f"Descifrado verificado: {output}")
