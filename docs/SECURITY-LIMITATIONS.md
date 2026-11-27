# BLACKVAULT — Limitaciones de seguridad y estado de hallazgos

Este documento consolida las limitaciones de seguridad vigentes y el estado de los hallazgos de las revisiones independientes. Ninguna afirmación de resultado de pruebas se reproduce aquí sin cita de su acta: `docs/evidence/F3-TESTS.md`, `docs/reviews/QA-REPORT.md`, `docs/reviews/SEC-FORMAT-REVIEW.md` y `docs/reviews/CODE-REVIEW.md`.

## 1. Limitaciones funcionales declaradas

| Limitación | Alcance real | Evidencia / estado |
|---|---|---|
| **Streaming no implementado** | Límite de 64 MiB en modo de operación única; por encima se rechaza con mensaje explícito. | `docs/reviews/SEC-FORMAT-REVIEW.md`: veredicto **APROBADO CON CONDICIONES**, decisión operativa «streaming NO PUEDE implementarse todavía»; 12 hallazgos (F-01 a F-12) y condiciones C-01 a C-08 abiertas. CA-07 y prueba 9 siguen bloqueados. |
| **Pruebas de streaming en SKIP** | `tests/unit/test_streaming.py:11` y `:16`, motivo «pendiente de aprobación de Seguridad». | `docs/evidence/F3-TESTS.md` §7 (`53 passed, 2 skipped`, verificado tras ciclo 2) y auditoría inicial de QA en `docs/reviews/QA-REPORT.md` V-05 (`34 passed, 2 skipped`). |
| **Argon2id no disponible en v1** | Decisión 3 del CO; la API existe en `cryptography` 46.0.7 pero permanece deshabilitada; no se instaló `argon2-cffi`. | `docs/evidence/F2-VERIFICATION.md` §4; opción `[09]` acorde (`QA-REPORT.md` CLI-09). |
| **Cobertura multiplataforma** | Solo macOS 15.8.2 (x86_64). Linux y Windows no disponibles para la batería. | `DECISIONS.md` §23 (primera entrega macOS con núcleo portable); `QA-REPORT.md` QA-13 PASS en macOS y QA-13b BLOQUEADO en Linux/Windows. No se afirma cobertura multiplataforma. |
| **ACL de Windows pendiente** | `permissions.py` usa `os.chmod` en Windows, que no establece ACL de solo propietario; `is_restricted` devuelve `False`. | `docs/reviews/CODE-REVIEW.md` H-10 (MEDIO). No bloqueante mientras la entrega sea macOS; debe documentarse y resolverse antes de soportar Windows. |
| **Respaldo Base64 sin ID (H-01)** | La importación de Base64 literal asignaba un nuevo `key_id` y hacía indecriptibles los archivos anteriores. | CORREGIDO en ciclo 1: `id:base64` obligatorio o ID explícito para Base64 puro; evidencia en `docs/evidence/F3-TESTS.md` §6. |
| **Dependencias fijadas en el manifest** | `pyproject.toml` declara `cryptography==46.0.7`, `rich==14.2.0`, `PyNaCl==1.6.2` y `pytest==8.4.2` (dev). | CORREGIDO en ciclo 1; versiones reales también en `docs/evidence/F2-VERIFICATION.md`. |
| **Puertos Docker en `0.0.0.0`** | n8n (5678), brain-service (8001) y ollama (11434) publicados en todas las interfaces. | Riesgo de infraestructura del departamento, **no del producto**. `DECISIONS.md` §28 §33 y `docs/spec/BLACKVAULT-SPEC.md` §16. No se ha autorizado recrear contenedores. |

## 2. Estado de los hallazgos de Seguridad (formato, F-01 a F-12)

Fuente: `docs/reviews/SEC-FORMAT-REVIEW.md` §4. Veredicto del revisor: **APROBADO CON CONDICIONES** sobre el **diseño**; no aprueba implementación de streaming.

| ID | Severidad | Tema | Estado documental |
|---|---|---|---|
| F-01 | ALTO | Construcción XOR de nonce propia, sin argumento formal. | Abierto; bloquea streaming. Remediación: patrón publicado NIST SP 800-38D §8.2.1 o argumento firmado. |
| F-02 | ALTO | Separación de usos de clave para el commit sin decidir. | Abierto; bloquea streaming. Prever HKDF con dominio separado; nunca derivar de `key_id`. |
| F-03 | ALTO | Batería adversarial no ejecutada; CA-07 y prueba 9 bloqueados. | Abierto en el acta de Seguridad; la batería disponible solo cubre modo de operación única. |
| F-04 | MEDIO | Presupuesto de invocaciones GCM por clave no acotado. | Abierto. |
| F-05 | MEDIO | `MAX_FILE_SIZE` sin comprobación de espacio libre. | Abierto. |
| F-06 | MEDIO | Validación temprana insuficiente de cotas y `chunk_size` en descifrado. | Abierto. |
| F-07 | MEDIO | Archivo vacío: riesgo de atajo que omita la verificación de etiqueta. | Tratado en la modalidad implementada: `docs/evidence/F3-TESTS.md` prueba 8 registró `enc_size=73`, recuperación de 0 bytes y rechazo con tag manipulado. |
| F-08 | BAJO | El «registro de compromiso» no es *key commitment*. | Pendiente de aclaración semántica. |
| F-09 | BAJO | Bits reservados de `flags` sin rechazo explícito. | Abierto; véase también H-07 de Code Review. |
| F-10 | BAJO | AAD debe construirse desde bytes leídos, también en streaming. | Aplicado en modo de operación única (`CODE-REVIEW.md` §3, punto fuerte 2). |
| F-11 | BAJO | Modo decidido por umbral frente a `flags`. | Abierto para streaming. |
| F-12 | MEDIO | Condición C1: biblioteca no verificada al redactar el acta. | **Cerrada** por `docs/evidence/F2-VERIFICATION.md` §5: `cryptography` 46.0.7 seleccionada con evidencia. |

Mientras C-01 a C-08 permanezcan abiertas, rige la decisión operativa: `core/streaming.py` sin funcionalidad, sin invocación desde CLI, servicio o prueba. El diseño no se aprueba por silencio ni por transcurso de tiempo.

## 3. Estado de los hallazgos de Code Review (H-01 a H-17)

Fuente: `docs/reviews/CODE-REVIEW.md` §2 (veredicto inicial **RECHAZADO**), `docs/reviews/CODE-REVIEW-CYCLE1.md` (veredicto final **APROBADO CON CONDICIONES**, 17/17 hallazgos corregidos). Resumen inicial: 0 CRÍTICO, 3 ALTO, 7 MEDIO, 7 BAJO (17 hallazgos).

| ID | Severidad | Tema | Estado documental |
|---|---|---|---|
| H-01 | ALTO | Importar Base64 literal cambia el `key_id` y rompe la recuperación. | CORREGIDO en ciclo 1 (`id:base64`, ID obligatorio para Base64 puro), confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |
| H-02 | ALTO | Ventana de exposición y fallo silencioso al aplicar permisos de clave. | CORREGIDO en ciclo 1 (0600 desde creación, `OSError` propagado), confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |
| H-03 | ALTO | Sin README ni dependencias fijadas en el manifest. | CORREGIDO en ciclo 1 (README + 7 documentos, `dependencies` fijadas en `pyproject.toml`), confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |
| H-04 | MEDIO | Sobrescritura silenciosa de archivos de clave al importar un ID duplicado. | CORREGIDO en ciclo 1, confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |
| H-05 | MEDIO | CLI depende directamente de `keys/`; violación de capas. | CORREGIDO en ciclo 1 (`KeyService.with_default_store()`), confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |
| H-06 | MEDIO | Errores distinguibles entre manipulación de longitud y fallo de autenticación. | CORREGIDO en ciclo 1 (errores post-cabecera unificados), confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |
| H-07 | MEDIO | Bits reservados de `flags` no rechazados. | CORREGIDO en ciclo 1 (`flags` exactamente `0x00`), confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |
| H-08 | MEDIO | Redacción excesiva que elimina trazabilidad de eventos de clave. | CORREGIDO en ciclo 1 (redacción campo por campo), confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |
| H-09 | MEDIO | Evidencia agregada, no por caso. | CORREGIDO en ciclo 1 (evidencia individual por caso), confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |
| H-10 | MEDIO | Permisos Windows no conformes con RF-16. | Aceptado como limitación documentada mientras la entrega sea macOS. |
| H-11 | BAJO | Aserción amplia en prueba de magic. | CORREGIDO en ciclo 1, confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |
| H-12 | BAJO | Código muerto: `ensure_no_overwrite`. | CORREGIDO en ciclo 1, confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |
| H-13 | BAJO | Resolución frágil del directorio de logs. | CORREGIDO en ciclo 1 (variable de entorno), confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |
| H-14 | BAJO | Umbral de 64 MiB sin registro operativo. | Registrado en documentación; pendiente de registro en `DECISIONS.md`. |
| H-15 | BAJO | Prueba de logs dependiente del estado del repositorio. | CORREGIDO en ciclo 1 (logs aislados), confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |
| H-16 | BAJO | Cobertura de aceptación parcial para sobrescritura e interrupción. | CORREGIDO en ciclo 1 (pruebas añadidas), confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |
| H-17 | BAJO | Validación de longitud de nonce delegada a la biblioteca. | CORREGIDO en ciclo 1, confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |

## 4. Resultados de pruebas citados (no ejecutados en este documento)

- `docs/evidence/F3-TESTS.md` §7: `55 collected`, **53 passed, 2 skipped**, 0 failed (tras ciclo 2 de corrección).
- `docs/reviews/QA-REPORT.md` §1 y V-05: recuento y motivo de los SKIP **confirmados de forma independiente**. Veredicto **APROBADO CON CONDICIONES**.
- `docs/reviews/QA-REPORT.md` §7: 27 PASS, 0 FAIL, 2 SKIP, 1 BLOQUEADO (prueba 13 en Linux/Windows), 0 defectos críticos o altos.
- `docs/reviews/CODE-REVIEW-CYCLE1.md` §1: **APROBADO CON CONDICIONES**; 17/17 hallazgos corregidos; pytest `49 passed, 2 skipped`.
- `docs/reviews/SEC-CYCLE2-VERIFY.md`: S-01 y S-02 **CERRADOS**; sin hallazgos de seguridad abiertos que bloqueen la entrega.
- `docs/reviews/SEC-FORMAT-REVIEW.md` §1: **APROBADO CON CONDICIONES**; streaming bloqueado.
- `docs/evidence/F2-VERIFICATION.md` §5: `cryptography` 46.0.7 seleccionada; `PyNaCl` descartada para AES-256-GCM.

CA-08 y CA-09 disponen de actas de QA, Seguridad y Code Reviewer ciclo 1; el cierre formal se reporta al CO en `PROJECT_STATUS.md` y `docs/reports/PROJECT-CONTROL-VERIFICATION.md`.

## 5. Gobernanza

No se publica, se hace commit ni se despliega sin autorización del CO. No se aprueba el propio trabajo, no se afirma una prueba sin evidencia citada y no se exponen claves ni secretos. Las condiciones C1 a C5 (`docs/spec/BLACKVAULT-SPEC.md`) y la puerta F1-05 permanecen vigentes según `DECISIONS.md` y `BLOCKERS.md`.
