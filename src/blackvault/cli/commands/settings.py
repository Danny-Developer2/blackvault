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
        f"Algoritmo: {settings.ALGORITHM} · .enc v1 / .bvault v2\n"
        f"Límite de archivo único: {settings.MAX_FILE_SIZE // (1024 * 1024)} MiB (v1)\n"
        f"Cota streaming: {settings.STREAM_MAX_FILE_SIZE // (1024 ** 3)} GiB · "
        f"factor de espacio: {settings.SPACE_FACTOR_DEFAULT:.1f} "
        f"(mínimo {settings.SPACE_FACTOR_MIN:.1f}; reducirlo aumenta el riesgo de fallo)\n"
        "Derivación desde contraseña (Argon2id): NO DISPONIBLE EN V1 "
        "hasta decisión del CO (decisión 3)\n"
        "Modo streaming: ACTIVADO (v1.1 · cierre de Seguridad 2026-11-27)"
    )
    renderer.panel(content, "SECURITY CONFIGURATION")
