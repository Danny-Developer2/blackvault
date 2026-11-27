# Changelog

Todas las entradas significativas de BLACKVAULT se registran en este archivo. El formato sigue la convención de changelog ascendente: la versión más reciente aparece primero. Las afirmaciones sobre resultados de pruebas se citan a las actas correspondientes; no se presentan como ejecución propia de este documento.

## [1.2.0] — 2026-11-27

**Estado:** incremento **IMPLEMENTADO**, en ciclo de corrección 1 tras QA y Code Review; **sin commit ni publicación**. No se afirma aprobación final ni ejecución de `P-V12-REAL` (ruta de datos no disponible). Las fijaciones SF-1..SF-5, la cota de 8 GiB y la barrera `STREAMING_APPROVED` permanecen intactas.

### Añadido

- Vía de archivos individuales v2 `.bvault` con streaming autenticado de un solo reader, manifiesto vacío (`kind=1`, `entry_count=0`) y sufijo `_file.dec`; `.enc` v1 se lee con analizador separado, sin conversión.
- Guarda de espacio compartida (`files/space.py`) con factor por defecto 2.0, mínimo 1.0 y margen fijo de 64 MiB; cota operativa `STREAM_MAX_FILE_SIZE = 8 GiB` conservada (D-9).

### Corregido

- H-01 (ALTA): `Header` vuelve a importarse en `src/blackvault/integrity/verifier.py`, restaurando la evaluación de anotaciones en Python 3.10-3.13.
- H-03 (BAJA): `validate_space_factor()` se invoca al inicio de `encrypt_folder` y `decrypt_folder`, antes de `walk_folder` y de la lectura de cabecera (C-6).
- O-01: versión de aplicación 1.2.0 en `settings.VERSION`, `__init__.__version__` y banner (que deriva de `settings.VERSION`).

### Estado de pruebas (citado)

- `docs/evidence/V12-F3-TESTS.md`, sección «Ciclo de correccion 1»: `.venv/bin/python -m pytest -q` → **151 passed, 0 skipped, EXIT=0** (ejecución real tras las correcciones).
- `P-V12-REAL` sigue **PENDIENTE**: no se ejecutó sobre datos reales.

## [1.1.0] — 2026-11-27

**Estado:** incremento **IMPLEMENTADO, APROBADO Y ACTIVADO**; **no publicado**. `docs/reviews/V11-SEC-FINAL-CLOSURE.md` emitió **CONDICIONES CERRADAS CON OBSERVACIONES** y **ACTIVACIÓN DE STREAMING AUTORIZADA**: 5/5 hallazgos (F-03, F-04, F-05, F-07, F-12) y 8/8 condiciones (C-01, C-03..C-08; C-02 ya cerrada) quedaron CERRADAS, con observaciones no bloqueantes (P-34, P-38, R-1..R-3). QA dictaminó **APROBADO 13/13** (`docs/reviews/V11-QA-REVERIFY.md` §5) y Code Review **APROBADO** (`docs/reviews/V11-CODE-REVERIFY.md` §1). `STREAMING_APPROVED = True` (`src/blackvault/config/settings.py:22`); las opciones `[10]`/`[11]` y el formato `.bvault` están operativos. El directorio real de fotos ya fue cifrado y verificado (`docs/evidence/V11-REAL-FOLDER.md`).

### Añadido (implementación y documentación)

- Especificación `docs/spec/BLACKVAULT-V1.1-SPEC.md` y actas `V11-BA-REVIEW.md`, `V11-CTO-ARCHITECTURE.md`, `V11-SEC-DESIGN-DECISION.md`, `V11-F2-VERIFICATION.md`, `V11-F3-TESTS.md`, `V11-QA-REVERIFY.md`, `V11-CODE-REVERIFY.md` y `V11-SEC-FINAL-CLOSURE.md`, con las fijaciones obligatorias de formato y el cierre final.
- Implementación del contenedor único `.bvault` con manifiesto cifrado (B1, decisión cerrada por el CO): nombres y rutas confidenciales, cabecera v2 de 78 bytes, AES-256-GCM por chunks con AAD desde bytes leídos, nonce con prefijo aleatorio de 32 bits y contador global monótono por clave, presupuesto de 2^32 invocaciones y commit derivado con HKDF-Expand desde la clave maestra. El registro es una prueba de completitud de secuencia, **no key commitment**.
- Interfaz activa: opciones `[10] Encrypt Folder` y `[11] Decrypt Folder`, conservando sin cambios `00`-`09` (decisión v1.1-4); módulos `cli/commands/encrypt_folder.py`, `decrypt_folder.py`, `services/folder_service.py`, `files/walk.py`, `files/tree_write.py` e `integrity/manifest.py` presentes en el árbol.
- Compatibilidad operativa: `.enc` v1 (`0x0001`) se lee con analizador separado, sin degradación ni auto-conversión; los archivos nuevos usan `0x0002`.
- Cotas y decisiones registradas v1.1-2/v1.1-8: umbral de 64 MiB configurable (solo enruta en cifrado); `chunk_size` 1 MiB; `MAX_CHUNK_SIZE` 64 MiB; `MAX_ENTRIES` 100000; ruta 4096 bytes; `MAX_FILE_SIZE` de prueba ≥ 1.3 GB más margen; espacio libre ≈2× el volumen más margen con fallo cerrado; `STREAM_MAX_FILE_SIZE` 8 GiB desde v1.2; sin metadatos del sistema de archivos; rechazo de enlaces simbólicos en carpetas (en `[01]`/`[02]` un enlace a archivo regular se sigue y se cifra). Instantánea con aborto ante cambios; promoción atómica con destino inexistente.

### Cambiado (estado de puertas)

- Cierre formal: F-03, F-04, F-05, F-07, F-12 y C-01, C-03..C-08 **CERRADAS** en `V11-SEC-FINAL-CLOSURE.md` §3 (5/5 hallazgos, 8/8 condiciones, 0 ABIERtas); F-01, F-02, F-06, F-08..F-11 y C-02, cerrados en diseño, quedan reflejados en código y verificación. Puerta F1-05 concedida por el CO.
- `docs/evidence/V11-F2-VERIFICATION.md` registró `cryptography` 46.0.7, HKDF-Expand y AES-256-GCM verificados y la batería de referencia 9/9; `docs/evidence/V11-F3-TESTS.md` §7.2 registró la revalidación de producto (`113 passed, 2 skipped`), reproducida por QA (`V11-QA-REVERIFY.md` R-01) y Code Review (`V11-CODE-REVERIFY.md` §4).
- Memoria: crecimiento de RSS plano/no lineal (37,3/37,3 MiB al cuadruplicar 16→64 MiB; 45,5 MiB con 1,3 GiB, por debajo del umbral de 68 MiB) en `V11-QA-REVERIFY.md` R-10/R-11. Contador global con presupuesto 2^32 y reserva atómica instrumentada (`V11-SEC-FINAL-CLOSURE.md` §2.1).
- Estado de pruebas: `113 passed, 2 skipped` en las actas; tras la activación, los dos SKIP se convirtieron en pruebas activas y el estado informado del producto es **115 pruebas, 0 SKIP**.

### Limitaciones y pendientes

- Observaciones no bloqueantes del cierre (`V11-SEC-FINAL-CLOSURE.md` §5): P-34 (disco físicamente lleno no simulado; rama verificada por `OSError` inyectado), P-38 (crash real de SO no producido; atomicidad verificada por código y traza de `os.replace`), R-1 (`[06]` materializa el contenedor en RAM), R-2 (test de H-7 comprueba postcondiciones) y R-3 (`authenticate_stream_bytes` sin barrera por ser solo lectura).
- Sin publicación en GitHub: la publicación del incremento requiere autorización expresa adicional del CO (`DECISIONS.md` decisión v1.1-7), **no incluida en la activación**; tampoco se han realizado commit ni push.
- Argon2id no habilitado en v1.1 (decisión 3); ACL de Windows pendiente; ruta máxima 4096 bytes y `MAX_ENTRIES` 100000; cobertura de SO limitada a macOS.
- Ningún error de autenticidad revela su causa (mensaje uniforme) y ningún log, reporte ni configuración contiene secretos.
- El directorio real de fotos no ha sido cifrado en el marco de esta documentación; esa operación se hará después y se registrará por separado.

## [1.0.0] — 2026-11-27

_Registro histórico de la entrega 1.0.0: las limitaciones de streaming y las pruebas en SKIP descritas en esta sección quedaron resueltas en [1.1.0], según las actas citadas en la sección anterior._

**Estado:** entregada para revisión; **streaming pendiente** (bloqueado por Seguridad, decisión 5). Primera entrega macOS con núcleo portable (`DECISIONS.md` §23). No se ha publicado ni desplegado: se requiere autorización del CO.

### Añadido

- CLI de diez opciones (`00`-`09`) con banner ASCII, panel de estado, menú numerado, progreso y mensajes diferenciados de éxito, advertencia y error (`README.md` §4).
- Cifrado y descifrado de archivos individuales con AES-256-GCM, clave de 256 bits, nonce aleatorio de 12 bytes por operación y etiqueta de 16 bytes.
- Formato `.enc` v1 con cabecera canónica de 57 bytes autenticada como AAD y rechazo explícito de versiones no soportadas (`README.md` §7).
- Generación, importación, exportación y consulta de claves, con `key_id` de 16 bytes y metadatos obligatorios (fecha UTC, algoritmo y versión).
- Almacén de claves en `~/.blackvault/keys` (redirigible con `BLACKVAULT_KEYSTORE`) y opción `[09]` de configuración de seguridad.
- Verificación independiente de integridad y autenticidad sin entrega de contenido (`[06]`) y consulta de información de archivos y claves (`[07]`, `[08]`).
- Escritura segura de salidas mediante archivo temporal, `fsync` y renombrado atómico; control de sobrescritura con confirmación explícita.
- Documentación de entrega: `README.md`, `docs/INSTALL.md`, `docs/USER-MANUAL.md`, `docs/ARCHITECTURE.md`, `docs/KEY-BACKUP-RECOVERY.md` y `docs/SECURITY-LIMITATIONS.md`.

### Cambiado

- Biblioteca criptográfica seleccionada: `cryptography` 46.0.7 (API `AESGCM`), según el veredicto de `docs/evidence/F2-VERIFICATION.md` §5. `PyNaCl` 1.6.2 queda como comparativa documentada; su primitiva de alto nivel es XChaCha20-Poly1305 y su vía AES-GCM no es utilizable en este entorno.
- Entorno fijado: Python 3.14.9, `cryptography` 46.0.7, `rich` 14.2.0, `pytest` 8.4.2, `PyNaCl` 1.6.2, con macOS 15.8.2 como SO verificado (`docs/evidence/F2-VERIFICATION.md` §1-§3).

### Corregido

- Se documenta e implementa el formato de respaldo con identificador (`id:base64` o sobre JSON), evitando la pérdida de asociación clave-archivo descrita en H-01. Corregido y verificado en el ciclo 1 (`docs/evidence/F3-TESTS.md` §6, `docs/reviews/CODE-REVIEW-CYCLE1.md`).
- Se documenta el comando de ejecución con `PYTHONPATH=src`, requisito señalado en `docs/reviews/QA-REPORT.md` OBS-02, y la instalación reproducible con versiones fijadas.

### Estado de pruebas (citado)

- `docs/evidence/F3-TESTS.md` §7 registró de forma final `55 collected`, **53 passed, 2 skipped**, 0 failed (tras los ciclos 1 y 2 de corrección). `docs/reviews/QA-REPORT.md` §1 y V-05 confirmó de forma independiente el recuento inicial y el motivo de los SKIP.
- `docs/reviews/QA-REPORT.md` §7: veredicto **APROBADO CON CONDICIONES**; 27 PASS, 0 FAIL, 2 SKIP, 1 BLOQUEADO (prueba 13 en Linux/Windows), 0 defectos críticos o altos.
- `docs/reviews/SEC-FORMAT-REVIEW.md`: veredicto **APROBADO CON CONDICIONES** sobre el diseño; decisión operativa «streaming NO PUEDE implementarse todavía».
- `docs/reviews/CODE-REVIEW.md` emitió **RECHAZADO** inicialmente (H-01, H-02, H-03); `docs/reviews/CODE-REVIEW-CYCLE1.md` elevó el veredicto a **APROBADO CON CONDICIONES** con 17/17 hallazgos corregidos y 49 passed/2 skipped. `docs/reviews/SEC-CODE-REVIEW.md` aprobó con condiciones; S-01 y S-02 se cerraron en el ciclo 2 (`docs/reviews/SEC-CYCLE2-VERIFY.md`) con 53 passed/2 skipped. CA-08 y CA-09 disponen de actas de QA, Seguridad y Code Reviewer.

### Limitaciones y pendientes

- **Streaming pendiente:** `core/streaming.py` permanece sin funcionalidad; límite de 64 MiB para archivos, CA-07 y prueba 9 bloqueados, dos pruebas en SKIP. Requiere cerrar F-01 a F-12 y C-01 a C-08 de `docs/reviews/SEC-FORMAT-REVIEW.md`.
- Argon2id no disponible en v1 (decisión 3); opción `[09]` acorde.
- Cobertura de SO limitada a macOS; Linux y Windows pendientes de la decisión 2.
- ACL de Windows pendiente (H-10); única limitación de permisos vigente mientras la entrega sea macOS. H-02 (permisos 0600 desde creación) y H-08 (trazabilidad de logs) quedaron corregidos y confirmados.
- Dependencias fijadas en `pyproject.toml` (H-03 corregido); instalación reproducible documentada en `docs/INSTALL.md`.
- Evidencia individual por caso incorporada a `docs/evidence/F3-TESTS.md` (H-09 corregido); el árbol `tests/evidence/` no se creó, pero las actas enlazan cada caso con su prueba y salida.
- Sin publicación, commit ni despliegue: se requiere autorización del CO.
