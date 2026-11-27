"""Casos de uso [03], [04], [05] y [08] de gestión de claves."""
from pathlib import Path

from ..keys.codec import format_backup
from ..keys.key import KeyMaterial
from ..keys.store import KeyStore
from ..logging.secure_logger import log_event


class KeyService:
    def __init__(self, store: KeyStore):
        self.store = store

    @classmethod
    def with_default_store(cls) -> "KeyService":
        """Fábrica de la capa services: la CLI no construye KeyStore (H-05)."""
        return cls(KeyStore())

    def generate_key(self) -> KeyMaterial:
        key = KeyMaterial.generate()
        path = self.store.save(key)
        log_event("material_created", key_id=key.key_id.hex(), path=str(path), version=key.version)
        return key

    def list_metadata(self) -> list[dict]:
        return self.store.list_metadata()

    def get_key(self, key_id) -> KeyMaterial:
        return self.store.load(key_id)

    def import_key(self, source, key_id=None, overwrite: bool = False) -> KeyMaterial:
        key = self.store.import_backup(source, key_id=key_id, overwrite=overwrite)
        log_event("material_imported", key_id=key.key_id.hex(), version=key.version)
        return key

    def export_string(self, key: KeyMaterial) -> str:
        """Sólo bajo petición explícita del usuario (RF-04/RF-17).

        Incluye el ID para que el respaldo manual sea recuperable (H-01).
        """
        return format_backup(key.key, key.key_id)

    def export_key(self, key: KeyMaterial, destination, overwrite: bool = False) -> Path:
        """Exporta el respaldo sin sobrescribir salvo confirmación explícita (S-01)."""
        path = self.store.export(key, destination, overwrite=overwrite)
        log_event("material_exported", key_id=key.key_id.hex(), destination=str(path))
        return path

    def key_info(self, key_id) -> dict:
        return self.get_key(key_id).metadata()
