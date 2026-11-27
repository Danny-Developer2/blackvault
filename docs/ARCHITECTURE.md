# BLACKVAULT — Arquitectura

Resumen de la arquitectura propuesta por el CTO/Software Architect en `docs/reviews/CTO-ARCHITECTURE.md` §2-§3, contrastado con el árbol implementado. El diseño es modular en capas, con un núcleo criptográfico aislado y una fachada de servicios entre la CLI y el dominio.

## 1. Capas y responsabilidades

| Capa | Responsabilidad | Restricción de dependencias |
|---|---|---|
| `cli/` | Presentación: banner ASCII, menú 00-11 (con `[10]` y `[11]` disponibles en v1.1), captura de entradas, validaciones de interfaz, progreso y mensajes de éxito/advertencia/error. Cada opción es un módulo propio. | Solo depende de `services/`, `errors/`, `logging/` y `config/`. **No importa librerías criptográficas ni `core/`.** |
| `services/` | Orquestación de casos de uso: cifrar, descifrar, verificar, generar/importar/exportar clave y consultar información. | Depende de `core/`, `keys/`, `files/`, `integrity/`, `config/`, `errors/` y `logging/`. No depende de `cli/`. |
| `core/` | Único lugar autorizado para primitivas criptográficas: AES-256-GCM, nonce, KDF opcional y streaming (activado en v1.1). | Módulo puro: no depende de `cli/`, `keys/`, `files/` ni de la terminal. Solo RNG del SO y biblioteca verificada. |
| `keys/` | Generación de clave de 256 bits, `key_id`, metadatos, Base64, importación validada, exportación y permisos. | Usa `core/` para RNG y `files/` para escritura. Nunca expone material de clave a `logging/`. |
| `files/` | Validación de rutas, preservación del original, control de sobrescritura, escritura en temporal y renombrado atómico. | No implementa criptografía. |
| `integrity/` | Parseo y validación de la cabecera versionada, verificación de etiqueta y operación independiente de verificación. | Usa `core/`; no entrega contenido a la CLI. |
| `config/` | Parámetros globales y opción 09: almacén de claves, algoritmo, versión, límites y estado de Argon2id/streaming. | No guarda secretos. |
| `errors/` | Excepciones tipadas y traducción a mensajes claros sin detalles explotables. | Transversal; importada por todas las capas. |
| `logging/` | Logger seguro con lista de campos prohibidos y filtro de redacción. | Transversal; no importa capas de negocio. |
| `tests/` | Unitarias, integración y aceptación (13 casos con evidencia). | Unitarias e integración prueban servicios sin terminal; aceptación ejercita la CLI. |
| `docs/` | Especificación, revisiones, evidencia y manuales de ejecución desde entorno limpio. | Sin secretos ni claves reales. |

## 2. Flujo de dependencias

```text
  cli/  (menú y comandos 00-11; [10]/[11] disponibles en v1.1)
    |
    v
  services/  (orquestación de casos de uso)
    |       |        |        |
    v       v        v        v
  keys/   files/  integrity/  config/
    |       |        |
    +-------+--------+
            v
          core/  (AES-GCM, nonce, KDF opcional, streaming activado)

  errors/  y  logging/  <- transversales
```

Regla dura: **la CLI nunca implementa operaciones criptográficas**. Se verifica estáticamente: `tests/acceptance/test_cli.py` y la comprobación de `docs/reviews/QA-REPORT.md` V-07 (`total_count=0` de `cryptography`, `AESGCM` o imports de `core` bajo `cli/`) no encontraron coincidencias. `docs/reviews/CODE-REVIEW.md` H-05 señaló una desviación inicial: `cli/menu.py` importaba `KeyStore` directamente desde `keys/`. Corregido en el ciclo 1 mediante `KeyService.with_default_store()` y confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`.

## 3. Estructura de directorios propuesta e implementada

```text
BlackVault/
├── README.md, DECISIONS.md, PROJECT_STATUS.md, BLOCKERS.md, TASK_BOARD.md
├── CHANGELOG.md
├── pyproject.toml
├── docs/
│   ├── spec/        BRIEF.md, BLACKVAULT-SPEC.md, BLACKVAULT-V1.1-SPEC.md
│   ├── reviews/     BA-REVIEW.md, CTO-ARCHITECTURE.md, QA-REPORT.md,
│   │                SEC-FORMAT-REVIEW.md, CODE-REVIEW.md, V11-BA-REVIEW.md,
│   │                V11-CTO-ARCHITECTURE.md, V11-SEC-DESIGN-DECISION.md
│   ├── design/      F2-STREAMING-FORMAT.md
│   ├── evidence/    F2-VERIFICATION.md, F3-TESTS.md, V11-F2-VERIFICATION.md
│   ├── plan/        PM-EXECUTION-PLAN.md
│   ├── INSTALL.md, USER-MANUAL.md, ARCHITECTURE.md,
│   │   KEY-BACKUP-RECOVERY.md, SECURITY-LIMITATIONS.md
├── src/blackvault/
│   ├── __init__.py, __main__.py        # punto de entrada
│   ├── cli/          menu.py, banner.py, prompts.py, renderer.py, commands/
│   │                   (encrypt, decrypt, generate_key, import_key, export_key,
│   │                    verify, file_info, key_info, settings, exit)
│   │                   v1.1 implementado: encrypt_folder.py, decrypt_folder.py
│   ├── services/     encryption_service, decryption_service, verification_service,
│   │                   key_service, info_service
│   │                   v1.1 implementado: folder_service.py
│   ├── core/         aead.py, nonce.py, kdf.py, streaming.py (activado)
│   ├── keys/         key.py, codec.py, store.py, permissions.py
│   ├── files/        paths.py, safe_write.py, io_stream.py
│   │                   v1.1 implementado: walk.py, tree_write.py (AtomicTreeWriter)
│   ├── integrity/    format.py, verifier.py
│   │                   v1.1 implementado: manifest.py
│   ├── config/       settings.py
│   ├── errors/       exceptions.py
│   └── logging/      secure_logger.py
├── tests/            acceptance/, integration/, unit/, conftest.py
└── logs/             blackvault.log (generado por la aplicación)
```

`src/blackvault/` es el paquete importable; por eso la ejecución usa `PYTHONPATH=src` (`docs/reviews/QA-REPORT.md` OBS-02). El empaquetado multiplataforma sigue pendiente de la decisión 2 del CO.

## 4. Decisiones de diseño vigentes

- `core/streaming.py` es el coordinador del flujo por chunks y **está activado**: conserva `require_approval()` como barrera, ahora en `True` (`src/blackvault/config/settings.py:22`), y es invocado por los servicios desde `[10]`/`[11]` sin que la CLI importe `core/` ni criptografía. Cierre y autorización en `docs/reviews/V11-SEC-FINAL-CLOSURE.md`.
- Argon2id está presente como API en `cryptography` 46.0.7 pero deshabilitado en v1 (decisión 3); no se instaló `argon2-cffi`.
- El formato `.enc` v1 usa una cabecera canónica de 57 bytes como AAD y una sola operación AES-256-GCM con etiqueta de 16 bytes. Detalle en `README.md` §7.
- La criptografía se apoya en `cryptography` 46.0.7 (`AESGCM`), seleccionada con evidencia en `docs/evidence/F2-VERIFICATION.md` §5; `PyNaCl` queda como comparativa no adoptada.
- La escritura de salidas usa archivo temporal en el mismo directorio, `fsync` y `os.replace`, con limpieza en error (`src/blackvault/files/safe_write.py`).

## 5. Incremento v1.1 — arquitectura implementada y activada

El incremento v1.1 conserva la separación en capas y la regla de que la CLI nunca importa criptografía ni `core/`. El streaming está activado en código: `STREAMING_APPROVED = True` (`src/blackvault/config/settings.py:22`), con la barrera `require_approval()` intacta y aplicada por los servicios. Los módulos siguientes **existen y están operativos** en el árbol implementado (`docs/reviews/V11-CODE-REVERIFY.md` §2).

| Módulo implementado | Capa | Responsabilidad |
|---|---|---|
| `cli/commands/encrypt_folder.py`, `decrypt_folder.py` | `cli/` | Opciones `[10]` y `[11]`, disponibles; capturan rutas, muestran la advertencia de carpeta y delegan en `services/`. No importan `core/`. |
| `services/folder_service.py` | `services/` | Orquesta enumeración, instantánea, streaming, manifiesto y promoción del árbol. El hook determinista de prueba se inyecta aquí, nunca en `core/`. |
| `files/walk.py` | `files/` | Enumeración recursiva, rutas relativas canónicas, detección de tipos no regulares y captura de la instantánea. Sin criptografía. |
| `files/tree_write.py` | `files/` | `AtomicTreeWriter`, separado de `AtomicWriter`: directorio de preparación, `fsync` de directorio y promoción solo con destino inexistente. |
| `integrity/manifest.py` | `integrity/` | Serialización canónica y validación del manifiesto; construye el AAD desde bytes leídos. |
| `core/streaming.py` | `core/` | Coordinador del flujo por chunks, activado tras el cierre de condiciones de Seguridad y la puerta F1-05. Conserva `require_approval()`. |

El formato implementado del contenedor `.bvault` comprende: cabecera v2 de 78 bytes derivada de la única serialización canónica (`header_len` no es el literal 69; `metadata_len = 0`), `version = 0x0002`, AES-256-GCM por chunks con AAD que incluye la cabecera leída, el índice y la longitud, nonce de prefijo aleatorio de 32 bits más contador **global y monótono por clave** de 64 bits, presupuesto de 2^32 invocaciones por clave con reserva atómica crash-safe, y registro de cierre con `K_commit` derivada por HKDF desde la clave maestra. El registro es una prueba de completitud de la secuencia, **no key commitment**. El manifiesto viaja dentro del flujo de chunks, de modo que nombres y rutas permanecen cifrados.

La compatibilidad se resuelve con analizadores separados: `.enc` v1 (`0x0001`) se lee sin degradación ni auto-conversión y los archivos nuevos usan `0x0002`. Las cotas registradas son umbral de 64 MiB configurable, `chunk_size` 1 MiB, `MAX_CHUNK_SIZE` 64 MiB, `MAX_ENTRIES` 100000, ruta 4096 bytes, `MAX_FILE_SIZE` de prueba ≥ 1.3 GB más margen y espacio libre ≈2× el volumen. No se conservan metadatos del sistema de archivos, se rechazan enlaces simbólicos y tipos no regulares, cualquier cambio concurrente aborta sin salida y la promoción del árbol es atómica solo con destino inexistente.

Todas las causas de autenticidad comparten un mensaje uniforme e indistinguible, sin claves, nonces ni etiquetas, y ningún registro contiene secretos. Estado final de puertas (`docs/reviews/V11-SEC-FINAL-CLOSURE.md`, `docs/reviews/V11-QA-REVERIFY.md` §5 y `docs/reviews/V11-CODE-REVERIFY.md` §1): **CONDICIONES CERRADAS CON OBSERVACIONES** (5/5 hallazgos y 8/8 condiciones; residuales no bloqueantes P-34, P-38, R-1..R-3), QA **APROBADO 13/13** y Code Review **APROBADO**; `STREAMING_APPROVED = True` y `[10]`/`[11]` disponibles. La RSS es no lineal (45,5 MiB con 1,3 GiB, `V11-QA-REVERIFY.md` R-11), `cryptography` 46.0.7 y HKDF están verificados (`V11-F2-VERIFICATION.md`) y la compatibilidad v1/v2 no degrada (`V11-F3-TESTS.md` §4). No se ha cifrado el directorio real de fotos: se hará después de esta documentación y se registrará por separado. La publicación en GitHub del incremento exige autorización expresa del CO (decisión v1.1-7).
