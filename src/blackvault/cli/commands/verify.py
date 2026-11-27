"""[06] Verify Encrypted File (sin entregar contenido)."""
from .. import prompts, renderer
from . import choose_key


def run(ctx) -> None:
    source = prompts.ask("Ruta del archivo .enc o contenedor .bvault a verificar")
    if not source:
        renderer.warning("No se indicó ninguna ruta.")
        return
    key = choose_key(ctx, allow_generate=False)
    if key is None:
        return
    result = renderer.progress_run(
        "Verificando integridad y autenticidad...",
        lambda: ctx.verification.verify_file(source, key),
    )
    renderer.success(result.message)
    renderer.info(
        f"Formato v{result.header.version} · {result.header.algorithm} · "
        f"ID de clave: {result.header.key_id.hex()}"
    )
