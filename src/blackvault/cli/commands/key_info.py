"""[08] Key Information."""
from .. import prompts, renderer


def run(ctx) -> None:
    keys = ctx.key_service.list_metadata()
    if not keys:
        renderer.warning("No hay claves en el almacén local.")
        return
    key_id = prompts.ask("ID de clave (Enter = listar todas)")
    if not key_id:
        for item in keys:
            renderer.line(
                f"  • {item['key_id']} · {item['algorithm']} · "
                f"v{item['version']} · {item['created_at']}"
            )
        return
    data = ctx.info.key_info(key_id)
    renderer.panel("\n".join(f"{k}: {v}" for k, v in data.items()), "KEY INFO (sin material secreto)")
