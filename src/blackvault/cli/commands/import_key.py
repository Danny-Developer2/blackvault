"""[04] Import Encryption Key."""
from ...errors.exceptions import KeyIdRequiredError, OverwriteError
from .. import prompts, renderer


def run(ctx) -> None:
    source = prompts.ask("Ruta del respaldo o clave en Base64")
    if not source:
        renderer.warning("No se indicó ninguna clave ni respaldo.")
        return
    key_id = None
    overwrite = False
    while True:
        try:
            key = ctx.key_service.import_key(source, key_id=key_id, overwrite=overwrite)
            break
        except KeyIdRequiredError:
            key_id = prompts.ask("ID original de la clave (hex de 32 caracteres)")
            if not key_id:
                renderer.warning("Sin el ID original no se puede asociar el respaldo; importación rechazada.")
                return
        except OverwriteError:
            if not prompts.confirm("Ya existe una clave con este ID. ¿Sobrescribirla?"):
                renderer.warning("Importación cancelada; la clave existente se conserva.")
                return
            overwrite = True
    renderer.success(f"Clave importada y validada. ID: {key.key_id.hex()}")
    renderer.info(f"{key.algorithm} · v{key.version} · {key.created_at}")
