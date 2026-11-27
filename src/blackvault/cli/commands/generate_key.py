"""[03] Generate Encryption Key."""
from .. import renderer


def run(ctx) -> None:
    key = ctx.key_service.generate_key()
    renderer.success(f"Clave de 256 bits generada. ID: {key.key_id.hex()}")
    renderer.warning(
        "ADVERTENCIA DE EXPOSICIÓN: mostrar la clave en pantalla puede exponerla "
        "a personas con acceso a la terminal o a su historial. Cópiela a un "
        "almacén seguro y no la comparta."
    )
    renderer.line(
        f"Clave Base64 (respaldo manual con ID incluido): {ctx.key_service.export_string(key)}"
    )
    renderer.info(f"Creada: {key.created_at} · {key.algorithm} · v{key.version}")
