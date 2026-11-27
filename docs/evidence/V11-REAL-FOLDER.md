# BLACKVAULT v1.1 — Cifrado real del directorio de fotos

Fecha: 2026-11-27. Registro de una operación real sobre datos del usuario, no una prueba sintética.

- Origen: `<HOME>/Downloads/Photos/Photos-1-001` (directorio, 708 archivos, 1.3 GiB).
- Contenedor: `<HOME>/Downloads/Photos/Photos-1-001.bvault`
- Clave: ID `<key-id>` (AES-256-GCM, existente en el almacén). La clave NO se imprime en este acta.
- Interfaz: opción `[10] Encrypt Folder`, confirmación explícita, sin sobrescritura previa (el destino no existía).

Comandos y resultados reales

1. Cifrado: `printf '10\n<origen>\n<key_id>\ns\n' | PYTHONPATH=src .venv/bin/python -m blackvault`
   - `rc=0`
   - `[OK] Carpeta cifrada en el contenedor: <HOME>/Downloads/Photos/Photos-1-001.bvault`
   - `ID de clave asociado: <key-id>`
   - Tamaño del contenedor: 1 352 914 012 bytes.
2. Verificación `[06]` sobre el contenedor: `rc=0`, `[OK] Integridad y autenticidad verificadas (v2)`, `Formato v2 · AES-256-GCM · ID de clave <key-id>`.
3. Restauración real a directorio temporal aislado mediante `FolderService.decrypt_folder(..., destination=<tmp>/restaurada)`.
   - Archivos origen/destino: 708 / 708.
   - Árbol de rutas relativas idéntico: `True`.
   - Hash SHA-256 del árbol (nombres + bytes de cada archivo, orden deterministico) idéntico: `True`.

El directorio original NO fue modificado ni eliminado. El contenedor `.bvault` conserva permisos restrictivos (`-rw-------`). La clave debe respaldarse fuera de este equipo: sin ella el contenido no puede recuperarse.
