# BLACKVAULT v1.2 — FASE 3, evidencia real de pruebas

- **Documento:** `docs/evidence/V12-F3-TESTS.md`
- **Fase:** FASE 3 del incremento v1.2 (implementación + pruebas). No es auditoría independiente: el autor aplica, no aprueba su trabajo.
- **Dictamen aplicado:** `docs/reviews/V12-SEC-DESIGN.md` — **IMPLEMENTACIÓN V1.2 APROBADA CON CONDICIONES** (C-1..C-8). Decisiones operativas: `DECISIONS.md` puntos 14-17 (D-3, D-5, D-9 y D-10 cerrados; D-6/D-7/D-8 no se activan aquí).
- **Fecha:** 2026-11-27 (CST, UTC-06:00). Repositorio: `<HOME>/Desktop/BlackVault`, rama `main`, **sin commit ni publicación**.

## 1. Entorno real

```text
$ cd <HOME>/Desktop/BlackVault
$ .venv/bin/python -m pip show cryptography pytest rich PyNaCl | grep -E '^(Name|Version):'
Name: cryptography
Version: 46.0.7
Name: pytest
Version: 8.4.2
Name: rich
Version: 14.2.0
Name: PyNaCl
Version: 1.6.2

$ df -h .
Filesystem      Size    Used   Avail Capacity  Mounted on
/dev/disk1s1    177Gi   135Gi    22Gi     86%  /System/Volumes/Data
```

SO: macOS 15.8.2 (x86_64). El espacio se consultó antes y después de la batería; la caída de 30 GiB a 22 GiB corresponde a los archivos temporales de pruebas de gran volumen gestionados por `pytest`. **No se ejecutó `P-V12-REAL` sobre `<HOME>/Downloads/Photos/Photos-1-005`.**

Cota configurada en producto: `settings.STREAM_MAX_FILE_SIZE = 8 * 1024 ** 3` (8 GiB), conservando `BLACKVAULT_STREAM_MAX_FILE_SIZE`. Factor de espacio: `BLACKVAULT_SPACE_FACTOR`, default 2.0, mínimo 1.0, margen fijo 64 MiB.

## 2. Comando y resultado

```text
$ .venv/bin/python -m pytest -q -s
.........................................................................................................................
[MEDICIÓN RSS REAL] 16 MiB: 37.4 MiB | 64 MiB: 37.4 MiB | delta: 0.0 MiB (volumen x4, chunk_size=1 MiB)
.
[RSS v1.2 200 MiB] {'encrypt': 43737088, 'verify': 44064768, 'decrypt': 43917312} umbral 83886080
.
[RSS v1.2 >2 GiB] {'encrypt': 44187648, 'verify': 44113920, 'decrypt': 43999232} umbral 83886080
................
151 passed in 47.87s
EXIT=0
```

- **151 pruebas, 0 fallos, 0 SKIP**: las **115 pruebas preexistentes** siguen pasando (se adaptaron las aserciones de nombre/versión a `.bvault` v2, y la fixture `enc_file` construye ahora un `.enc` v1 auténtico con el analizador separado, sin añadir una vía v1 al producto) más **36 pruebas nuevas v1.2**.
- Sin intervención manual: no se activó ni desactivó `STREAMING_APPROVED` (sigue `True` en producto; las pruebas v1.1 de barrera solo la conmutan en memoria como ya ocurría).

## 3. Cobertura v1.2 ejecutada

| Caso | Resultado real |
|---|---|
| Cota 8 GiB y factor 2.0/1.0 | `test_v12_space.py`: default 8 GiB; `ensure_free_space` = `F × estimated + 64 MiB`; factor 1.0 aceptado con margen; 0.9, 0.0, negativos, NaN, infinito y no numérico rechazados antes de leer o crear temporales. |
| Texto de `InsufficientSpaceError` | Comprobación byte a byte del mensaje con cifras y de la variante `OSError` sin cifras; distinto de «Formato o cota no soportada» y de autenticidad; sin claves, `key_id`, nonces ni etiquetas. |
| Guarda única | Prueba estática y de identidad: `encryption_service`, `decryption_service` y `folder_service` comparten el mismo objeto `ensure_free_space`; no queda otra llamada a `disk_usage(` fuera de `files/space.py`. |
| [01]/[02] streaming | Individual v2 `.bvault`, `kind=0x01`, `entry_count=0`, `metadata_len=0`, cabecera 78 bytes; sin acumular payload; salidas `_file.dec` frente a `.dec` v1 y `_restored` de carpeta. |
| Fixtures ISO/ZIP/HEIC/MP4 renombradas | 4/4 aceptadas (una de 65 MiB+1 >64 MiB), hash original = hash recuperado. Sin sniffing ni filtro por extensión/contenido. |
| 200 MiB y >2 GiB | Hash SHA-256 idéntico en ambos; >2 GiB (2.1 GiB, archivo disperso) sin `UnsupportedFormatError` de cota. Ver §4 para RSS. |
| Adversario | Clave incorrecta (mismo `key_id`), byte de chunk modificado, truncado, bytes añadidos, `commit_tag` modificado, reordenamiento de chunks e índice modificado: todos convergen en el mensaje uniforme de `AuthenticationError`; sin salida ni temporales. Archivo vacío: N=1 verificado. |
| v1 legible | `.enc` v1 cifra/resuelve por analizador separado, bytes intactos y hash idéntico; sin conversión. |
| [06]/[07] sobre individual v2 | `verify_v2_stream` → `authenticate_stream_file` → `_authenticate_stream(sink=None)`: una sola llamada autenticada, sin contenido ni `require_approval()`. `[07]` sin clave marca `autenticidad: sin verificar` y `confiable: False`; con clave, autentica y rechaza manipulación. |
| [10]/[11] regresión | Batería v1.1 completa (incluye symlinks, manifiesto, hook, árbol y fallo de `disk_usage` → ahora `InsufficientSpaceError`). |
| Secretos en logs | Se siembran clave, nonce y `commit_tag`; búsqueda en hex y Base64 en todos los artefactos: 0 coincidencias. |

## 4. RSS real (entrypoint no interactivo)

Medición con `python -m blackvault.bench --hook bv_v12_measure`, hook inyectado en la capa de servicios (nunca en `core/`), sin abrir el menú. `chunk_size` efectivo 4 MiB; umbral `4 × chunk_size + 64 MiB = 83 886 080 bytes` (~80 MiB).

| Volumen | cifrar | verificar | descifrar | Umbral |
|---|---:|---:|---:|---:|
| 200 MiB | 43 737 088 | 44 064 768 | 43 917 312 | 83 886 080 |
| 2,1 GiB | 44 187 648 | 44 113 920 | 43 999 232 | 83 886 080 |

El pico no crece con el volumen (Δ < 1 MiB entre 200 MiB y 2,1 GiB): no hay materialización del payload ni del contenedor. El banco de v1.1 (16 MiB vs 64 MiB con `chunk_size` 1 MiB) dio 37,4 MiB en ambos casos.

## 5. Límites y pendientes

- `STREAM_MAX_FILE_SIZE = 8 GiB` **no se eliminó**: archivos mayores siguen siendo rechazados por cota con `UnsupportedFormatError`, texto distinto del de espacio, según `V12-SEC-DESIGN.md` §3.1.
- `P-V12-REAL` (carpeta real `Photos-1-005`, 1326 archivos, 5,1 GiB, vía `[10]`/`[11]`) sigue **PENDIENTE**; lo ejecutará el orquestador tras la auditoría. No se ha cifrado ningún directorio real de fotos en esta fase.
- No se han modificado SF-1..SF-5: nonce global 32+64, presupuesto 2^32, commit HKDF desde clave maestra, AAD desde bytes leídos, `header_len = 78`.
- No se ha publicado ni comiteado. Quedan para el orquestador: QA, auditoría de Seguridad, revisión de código y, solo con autorización expresa, commit/publicación.

---

## Ciclo de correccion 1

Correcciones aplicadas tras `docs/reviews/V12-CODE-REVIEW.md` (H-01, H-03, O-01) y `docs/reviews/V12-QA-REPORT.md`: importación de `Header` en `integrity/verifier.py`, `validate_space_factor()` al inicio de `encrypt_folder`/`decrypt_folder` (C-6) y versión 1.2.0 en `settings.VERSION`, `__init__.__version__` y banner (a través de `settings.VERSION`). No se tocaron documentación de usuario, actas de auditoría, spec, SF-1..SF-5, la cota de 8 GiB ni la barrera. H-02 / QA-V12-01 y QA-V12-02 quedan para el orquestador en la documentación de usuario.

Comando ejecutado de verdad en `<HOME>/Desktop/BlackVault` tras las correcciones:

```text
$ .venv/bin/python -m pytest -q
........................................................................ [ 47%]
........................................................................ [ 95%]
.......                                                                  [100%]
151 passed in 37.18s
EXIT=0
```

**Resultado: 151 passed, 0 failed, 0 skipped, EXIT=0.** No se ejecutó `P-V12-REAL`: la ruta de datos indicada en el acta de QA ya no existe en este entorno.
