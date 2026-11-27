# BLACKVAULT — Arquitectura

Resumen de la arquitectura propuesta por el CTO/Software Architect en `docs/reviews/CTO-ARCHITECTURE.md` §2-§3, contrastado con el árbol implementado. El diseño es modular en capas, con un núcleo criptográfico aislado y una fachada de servicios entre la CLI y el dominio.

## 1. Capas y responsabilidades

| Capa | Responsabilidad | Restricción de dependencias |
|---|---|---|
| `cli/` | Presentación: banner ASCII, menú 00-09, captura de entradas, validaciones de interfaz, progreso y mensajes de éxito/advertencia/error. Cada opción es un módulo propio. | Solo depende de `services/`, `errors/`, `logging/` y `config/`. **No importa librerías criptográficas ni `core/`.** |
| `services/` | Orquestación de casos de uso: cifrar, descifrar, verificar, generar/importar/exportar clave y consultar información. | Depende de `core/`, `keys/`, `files/`, `integrity/`, `config/`, `errors/` y `logging/`. No depende de `cli/`. |
| `core/` | Único lugar autorizado para primitivas criptográficas: AES-256-GCM, nonce, KDF opcional y streaming (bloqueado). | Módulo puro: no depende de `cli/`, `keys/`, `files/` ni de la terminal. Solo RNG del SO y biblioteca verificada. |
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
  cli/  (menú y comandos 00-09)
    |
    v
  services/  (orquestación de casos de uso)
    |       |        |        |
    v       v        v        v
  keys/   files/  integrity/  config/
    |       |        |
    +-------+--------+
            v
          core/  (AES-GCM, nonce, KDF opcional, streaming bloqueado)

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
│   ├── spec/        BRIEF.md, BLACKVAULT-SPEC.md
│   ├── reviews/     BA-REVIEW.md, CTO-ARCHITECTURE.md, QA-REPORT.md,
│   │                SEC-FORMAT-REVIEW.md, CODE-REVIEW.md
│   ├── design/      F2-STREAMING-FORMAT.md
│   ├── evidence/    F2-VERIFICATION.md, F3-TESTS.md
│   ├── plan/        PM-EXECUTION-PLAN.md
│   ├── INSTALL.md, USER-MANUAL.md, ARCHITECTURE.md,
│   │   KEY-BACKUP-RECOVERY.md, SECURITY-LIMITATIONS.md
├── src/blackvault/
│   ├── __init__.py, __main__.py        # punto de entrada
│   ├── cli/          menu.py, banner.py, prompts.py, renderer.py, commands/
│   │                   (encrypt, decrypt, generate_key, import_key, export_key,
│   │                    verify, file_info, key_info, settings, exit)
│   ├── services/     encryption_service, decryption_service, verification_service,
│   │                   key_service, info_service
│   ├── core/         aead.py, nonce.py, kdf.py, streaming.py (reservado)
│   ├── keys/         key.py, codec.py, store.py, permissions.py
│   ├── files/        paths.py, safe_write.py, io_stream.py
│   ├── integrity/    format.py, verifier.py
│   ├── config/       settings.py
│   ├── errors/       exceptions.py
│   └── logging/      secure_logger.py
├── tests/            acceptance/, integration/, unit/, conftest.py
└── logs/             blackvault.log (generado por la aplicación)
```

`src/blackvault/` es el paquete importable; por eso la ejecución usa `PYTHONPATH=src` (`docs/reviews/QA-REPORT.md` OBS-02). El empaquetado multiplataforma sigue pendiente de la decisión 2 del CO.

## 4. Decisiones de diseño vigentes

- `core/streaming.py` existe solo como espacio reservado: contiene barreras que fallan (`StreamingNotApprovedError`); no puede invocarse desde CLI, servicio ni prueba. Motivo: `docs/reviews/SEC-FORMAT-REVIEW.md`, decisión operativa «streaming NO PUEDE implementarse todavía».
- Argon2id está presente como API en `cryptography` 46.0.7 pero deshabilitado en v1 (decisión 3); no se instaló `argon2-cffi`.
- El formato `.enc` v1 usa una cabecera canónica de 57 bytes como AAD y una sola operación AES-256-GCM con etiqueta de 16 bytes. Detalle en `README.md` §7.
- La criptografía se apoya en `cryptography` 46.0.7 (`AESGCM`), seleccionada con evidencia en `docs/evidence/F2-VERIFICATION.md` §5; `PyNaCl` queda como comparativa no adoptada.
- La escritura de salidas usa archivo temporal en el mismo directorio, `fsync` y `os.replace`, con limpieza en error (`src/blackvault/files/safe_write.py`).
