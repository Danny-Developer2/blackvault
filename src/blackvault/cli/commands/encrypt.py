"""[01] Encrypt File."""
from ...errors.exceptions import OverwriteError
from .. import prompts, renderer
from . import choose_key


def run(ctx) -> None:
    source = prompts.ask("Ruta del archivo a cifrar")
    if not source:
        renderer.warning("No se indicó ninguna ruta.")
        return
    key = choose_key(ctx, allow_generate=True)
    if key is None:
        return
    prompts.warn_before_encrypt()
    if not prompts.confirm("¿Continuar con el cifrado?"):
        renderer.warning("Cifrado cancelado por el usuario.")
        return
    try:
        output = renderer.progress_run(
            "Cifrando (AES-256-GCM)...",
            lambda: ctx.encryption.encrypt_file(source, key, overwrite=False),
        )
    except OverwriteError:
        if not prompts.confirm("El destino ya existe. ¿Sobrescribirlo explícitamente?"):
            renderer.warning("Operación cancelada; el archivo existente se conserva.")
            return
        output = renderer.progress_run(
            "Cifrando (AES-256-GCM)...",
            lambda: ctx.encryption.encrypt_file(source, key, overwrite=True),
        )
    renderer.success(f"Cifrado completado: {output}")
    renderer.info(f"ID de clave asociado: {key.key_id.hex()}")
