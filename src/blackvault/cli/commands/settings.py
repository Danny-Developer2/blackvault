"""[09] Security Configuration."""
from ...config import settings
from .. import renderer


def run(ctx) -> None:
    store_dir = settings.get_keystore_dir()
    count = len(ctx.key_service.list_metadata())
    if store_dir.exists():
        state = "presente"
    else:
        state = "no creado aún"
    content = (
        f"Almacén de claves: {store_dir} ({state}, {count} clave(s))\n"
        f"Algoritmo: {settings.ALGORITHM} · Formato .enc v{settings.FORMAT_VERSION}\n"
        f"Límite de archivo único: {settings.MAX_FILE_SIZE // (1024 * 1024)} MiB\n"
        "Derivación desde contraseña (Argon2id): NO DISPONIBLE EN V1 "
        "hasta decisión del CO (decisión 3)\n"
        "Modo streaming: PENDIENTE DE REVISIÓN CRIPTOGRÁFICA; no implementado (decisión 5)"
    )
    renderer.panel(content, "SECURITY CONFIGURATION")
