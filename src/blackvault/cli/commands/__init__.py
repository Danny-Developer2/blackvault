"""Adaptadores delgados: validan entrada y delegan en servicios."""
from ...errors.exceptions import BlackVaultError
from ...services.key_service import KeyService
from .. import renderer
from .. import prompts


def choose_key(ctx, allow_generate: bool = True):
    """Selecciona una clave del almacén o genera una nueva (opción 01/02/06)."""
    keys = ctx.key_service.list_metadata()
    if keys:
        renderer.info(f"Claves disponibles en el almacén ({len(keys)}):")
        for item in keys:
            renderer.line(f"    • {item['key_id']}  {item['algorithm']}  {item['created_at']}")
    label = "ID de clave (Enter = generar una nueva)" if allow_generate else "ID de clave"
    if allow_generate is False and len(keys) == 1:
        label = f"ID de clave (Enter = usar {keys[0]['key_id']})"
    chosen = prompts.ask(label)
    if chosen:
        try:
            return ctx.key_service.get_key(chosen)
        except BlackVaultError as exc:
            renderer.error(str(exc))
            return None
    if allow_generate:
        key = ctx.key_service.generate_key()
        renderer.success(f"Clave nueva generada y guardada. ID: {key.key_id.hex()}")
        return key
    if len(keys) == 1:
        return ctx.key_service.get_key(keys[0]["key_id"])
    renderer.warning("No se indicó una clave válida.")
    return None
