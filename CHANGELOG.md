# Changelog

Todas las entradas significativas de BLACKVAULT se registran en este archivo. El formato sigue la convención de changelog ascendente: la versión más reciente aparece primero. Las afirmaciones sobre resultados de pruebas se citan a las actas correspondientes; no se presentan como ejecución propia de este documento.

## [1.0.0] — 2026-11-27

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
