# BLACKVAULT — Limitaciones de seguridad y estado de hallazgos

Este documento consolida las limitaciones de seguridad vigentes y el estado de los hallazgos de las revisiones independientes. Ninguna afirmación de resultado de pruebas se reproduce aquí sin cita de su acta: `docs/evidence/F3-TESTS.md`, `docs/reviews/QA-REPORT.md`, `docs/reviews/SEC-FORMAT-REVIEW.md`, `docs/reviews/CODE-REVIEW.md`, `docs/evidence/V11-F2-VERIFICATION.md`, `docs/evidence/V11-F3-TESTS.md`, `docs/reviews/V11-QA-REVERIFY.md`, `docs/reviews/V11-CODE-REVERIFY.md` y `docs/reviews/V11-SEC-FINAL-CLOSURE.md`.

## 1. Limitaciones funcionales declaradas

| Limitación | Alcance real | Evidencia / estado |
|---|---|---|
| **Streaming y carpetas implementados, aprobados y activados** | El modo de operación única sigue limitado a 64 MiB; por encima se usa streaming autenticado. Las opciones `[10]`/`[11]` y el formato `.bvault` son producto operativo, no diseño pendiente. | `STREAMING_APPROVED = True` (`src/blackvault/config/settings.py:22`); cierre en `docs/reviews/V11-SEC-FINAL-CLOSURE.md`: **CONDICIONES CERRADAS CON OBSERVACIONES** y **ACTIVACIÓN DE STREAMING AUTORIZADA**. QA **APROBADO 13/13** (`V11-QA-REVERIFY.md` §5) y Code Review **APROBADO** (`V11-CODE-REVERIFY.md` §1). El directorio real de fotos ya fue cifrado y verificado (`docs/evidence/V11-REAL-FOLDER.md`). |
| **Estado de pruebas de streaming** | Los dos SKIP históricos de `tests/unit/test_streaming.py:11` y `:16` («pendiente de aprobación de Seguridad») se convirtieron en pruebas activas al activar la barrera. | Estado **auditado**: `113 passed, 2 skipped` (`docs/evidence/V11-F3-TESTS.md` §7.2; `docs/reviews/V11-QA-REVERIFY.md` R-01; `docs/reviews/V11-CODE-REVERIFY.md` §4). Estado informado tras la activación: **115 pruebas, 0 SKIP**. Recuento v1.0 en `docs/evidence/F3-TESTS.md` §7. |
| **Argon2id no disponible en v1.1** | Decisión 3 del CO; la API existe en `cryptography` 46.0.7 pero permanece deshabilitada; no se instaló `argon2-cffi`. | `docs/evidence/F2-VERIFICATION.md` §4; opción `[09]` acorde (`QA-REPORT.md` CLI-09). |
| **Cobertura multiplataforma** | Solo macOS 15.8.2 (x86_64). Linux y Windows no disponibles para la batería. | `DECISIONS.md` §23 (primera entrega macOS con núcleo portable); `QA-REPORT.md` QA-13 PASS en macOS y QA-13b BLOQUEADO en Linux/Windows. No se afirma cobertura multiplataforma. |
| **ACL de Windows pendiente** | `permissions.py` usa `os.chmod` en Windows, que no establece ACL de solo propietario; `is_restricted` devuelve `False`. | `docs/reviews/CODE-REVIEW.md` H-10 (MEDIO). No bloqueante mientras la entrega sea macOS; debe documentarse y resolverse antes de soportar Windows. |
| **Cotas del formato v2** | Ruta máxima 4096 bytes y `MAX_ENTRIES` 100000; `MAX_CHUNK_SIZE` 64 MiB; `STREAM_MAX_FILE_SIZE` **8 GiB** por defecto desde v1.2 (antes 2 GiB), conservando `BLACKVAULT_STREAM_MAX_FILE_SIZE`. | `src/blackvault/config/settings.py`; D-9 (`DECISIONS.md` punto 16) y dictamen `V12-SEC-DESIGN.md` §3.1; por encima de 8 GiB, `UnsupportedFormatError` de cota — mensaje distinto del de espacio. |
| **Guarda de espacio y error dedicado (v1.2)** | `ensure_free_space` exige `F × estimated + 64 MiB` antes de cualquier temporal. `BLACKVAULT_SPACE_FACTOR` default 2.0, mínimo 1.0; <1.0 se rechaza. `InsufficientSpaceError` distinta de formato/cota y autenticidad. | `docs/spec/BLACKVAULT-V1.2-SPEC.md` §14.1; `docs/reviews/V12-SEC-DESIGN.md` §3.2-3.3; evidencia `docs/evidence/V12-F3-TESTS.md`. |
| **Respaldo Base64 sin ID (H-01)** | La importación de Base64 literal asignaba un nuevo `key_id` y hacía indecriptibles los archivos anteriores. | CORREGIDO en ciclo 1: `id:base64` obligatorio o ID explícito para Base64 puro; evidencia en `docs/evidence/F3-TESTS.md` §6. |
| **Dependencias fijadas en el manifest** | `pyproject.toml` declara `cryptography==46.0.7`, `rich==14.2.0`, `PyNaCl==1.6.2` y `pytest==8.4.2` (dev). | CORREGIDO en ciclo 1; versiones reales también en `docs/evidence/F2-VERIFICATION.md` y `V11-F2-VERIFICATION.md`. |
| **Puertos Docker en `0.0.0.0`** | n8n (5678), brain-service (8001) y ollama (11434) publicados en todas las interfaces. | Riesgo de infraestructura del departamento, **no del producto**. `DECISIONS.md` §28 §33 y `docs/spec/BLACKVAULT-SPEC.md` §16. No se ha autorizado recrear contenedores. |

## 2. Estado de los hallazgos de Seguridad (v1.0 y v1.1)

Fuentes: `docs/reviews/SEC-FORMAT-REVIEW.md` §4 (historia de v1.0), `docs/reviews/V11-SEC-DESIGN-DECISION.md` §4-§6, `docs/evidence/V11-F2-VERIFICATION.md` §6 y el cierre final `docs/reviews/V11-SEC-FINAL-CLOSURE.md` (2026-11-27). **Veredicto vigente: CONDICIONES CERRADAS CON OBSERVACIONES y ACTIVACIÓN DE STREAMING AUTORIZADA.** «Cerrado en diseño» describe el origen del hallazgo; el estado actual de cada uno se indica en la columna «Estado final».

| ID | Severidad | Tema | Estado final |
|---|---|---|---|
| F-01 | ALTO | Construcción XOR de nonce propia. | **Cerrado** (`V11-SEC-FINAL-CLOSURE.md` §2.1): patrón publicado de 32 bits aleatorios más 64 bits de contador global, persistencia atómica implementada y probada. |
| F-02 | ALTO | Separación de usos de clave del commit. | **Cerrado**: HKDF-Expand con dominio separado desde la clave maestra, nunca desde `key_id`; uso verificado en `kdf.py` por `V11-SEC-FINAL-CLOSURE.md` §2.5 y `V11-CODE-REVERIFY.md`. |
| F-03 | ALTO | Batería adversarial sin evidencia en el producto. | **CERRADA** (`V11-SEC-FINAL-CLOSURE.md` §2.2): batería de referencia 9/9 (`V11-F2-VERIFICATION.md` §3) más revalidación de producto `113 passed, 2 skipped` (`V11-F3-TESTS.md` §7.2; QA R-01; Code Review APROBADO). |
| F-04 | MEDIO | Presupuesto de invocaciones GCM por clave. | **CERRADA** (`V11-SEC-FINAL-CLOSURE.md` §2.1): presupuesto 2^32, rotación anticipada, quema de rangos y reserva atómica crash-safe con `fsync` + `os.replace`, instrumentada por QA R-09. |
| F-05 | MEDIO | `MAX_FILE_SIZE` y comprobación de espacio libre. | **CERRADA con observación**: cotas en `settings.py:32-40`, ≈2× cabe (`V11-F2-VERIFICATION.md` §4), fallo cerrado de `disk_usage` (QA R-07) y RSS plano (QA R-10/R-11). Salvedad P-34/P-38 en el acta de cierre. |
| F-06 | MEDIO | Validación temprana de cotas y `header_len`. | **Cerrado**: `header_len = 78` derivado de la serialización canónica, `metadata_len = 0`, validación antes de bucles o asignaciones (`V11-CODE-REVERIFY.md`, C-06). |
| F-07 | MEDIO | Archivo vacío sin verificación de etiqueta. | **CERRADA** (`V11-SEC-FINAL-CLOSURE.md` §2.4): `N = 1` sin retorno anticipado, con prueba de producto (`test_v11_streaming.py:120`) y referencia C7-EMPTY PASS. |
| F-08 | BAJO | El registro de cierre como *key commitment*. | **Cerrado**: se denomina «prueba de completitud de la secuencia de chunks» y se declara que **no** es key commitment. |
| F-09 | BAJO | Bits reservados de `flags`. | **Cerrado**: máscara estricta (`FLAGS_STREAM = 0x00`) y campo `kind` explícito; error de formato/cota operativo (`V11-SEC-FINAL-CLOSURE.md` §2.6). |
| F-10 | BAJO | AAD desde bytes leídos. | **Cerrado**: `H_stream` es copia byte a byte de la cabecera leída; verificado en C-06. |
| F-11 | BAJO | Modo decidido por umbral frente a `flags`. | **Cerrado**: el umbral solo enruta en cifrado; en descifrado manda `flags` autenticado; `0x0002` en modos nuevos y analizador separado para v1, sin degradación. |
| F-12 | MEDIO | Biblioteca no verificada. | **CERRADA por evidencia** (`V11-F2-VERIFICATION.md` §1-§5 y §6, ratificada en `V11-SEC-FINAL-CLOSURE.md` §2.5): `cryptography` 46.0.7 en venv con versión fijada, HKDF-Expand y AES-256-GCM verificados el 2026-11-27 en macOS 15.8.2 / Python 3.14.9. Circunscrito a esa primitiva y ese entorno. |

### Condiciones C-01 a C-08

| Condición | Estado final | Fundamento (`V11-SEC-FINAL-CLOSURE.md` §3) |
|---|---|---|
| C-01 | **CERRADA** | Contador global y reserva atómica implementados y probados; traza real de dos `os.replace`, cero `O_TRUNC`, `starts [0,3]` (QA R-09). |
| C-02 | **Cerrada en diseño** | HKDF con dominio separado desde la clave maestra; disponibilidad (C-05) y revisión en código (C-06) tratadas por separado. |
| C-03 | **CERRADA con observación** | RSS 37,3/37,3 MiB en 16/64 MiB y 45,5 MiB con 1,3 GiB (< 68 MiB), hashes idénticos (QA R-10/R-11); fallo cerrado de espacio (QA R-07); cotas en `settings.py:32-40`. Salvedad P-34/P-38. |
| C-04 | **CERRADA** | Batería adversarial de producto ejecutada, QA **APROBADO 13/13** y Code Review **APROBADO**; `113 passed, 2 skipped` en las actas, 115/0 tras la activación. |
| C-05 | **CERRADA** | Primitivas HKDF-Expand y AES-256-GCM verificadas con `cryptography` 46.0.7 (`V11-F2-VERIFICATION.md` §1-§5 y §6). |
| C-06 | **CERRADA con observación** | Parseo canónico, AAD desde bytes leídos, `flags` estricto, sin re-salida antes de verificar y errores uniformes (`V11-CODE-REVERIFY.md` §5). Residual R-3 reconocido: `authenticate_stream_bytes` no invoca la barrera por ser solo lectura. |
| C-07 | **CERRADA** | Decisiones v1.1-2..8 registradas (`DECISIONS.md:36-43`), puntos 9-11 del CO en `:32-34` y puerta F1-05 concedida (`DECISIONS.md:9`, `PROJECT_STATUS.md:16`, `TASK_BOARD.md:9`, `BLOCKERS.md:10`). La activación **no** autoriza publicación. |
| C-08 | **CERRADA** | Indistinguibilidad confirmada por QA R-02/R-03/R-05/R-13 y Code Review H-6; mensaje único de autenticidad, sin secretos en logs. |

**Resumen:** 5/5 hallazgos y 8/8 condiciones CERRADAS, **0 ABIERtas**; veredicto **CERRADAS CON OBSERVACIONES**. La decisión operativa vigente es `STREAMING_APPROVED = True` con `[10]`/`[11]` disponibles y formato `.bvault` operativo. Observaciones no bloqueantes registro en `V11-SEC-FINAL-CLOSURE.md` §5: **P-34** (disco físicamente lleno no simulado; rama verificada por `OSError` inyectado), **P-38** (crash real de SO no producido; atomicidad verificada por código y traza de `os.replace`), **R-1** (`[06]` materializa el contenedor en RAM), **R-2** (test de H-7 comprueba postcondiciones) y **R-3** (`authenticate_stream_bytes` sin barrera por ser solo lectura). Más la limitación Windows de permisos y la inconsistencia documental de F1-05, ya resuelta en el acta de cierre. **No se ha cifrado el directorio real de fotos**: se hará después de esta documentación y se registrará por separado.

### Controles y cotas del formato v1.1 (implementados y activados)

- Contenedor `.bvault` único con manifiesto cifrado **en el flujo de chunks** (`metadata_len = 0`): nombres y rutas confidenciales; cabecera v2 de 78 bytes derivada de la serialización canónica; `version = 0x0002`.
- AES-256-GCM por chunks con AAD desde la cabecera leída; nonce = prefijo aleatorio de 32 bits más contador global monótono por clave de 64 bits; presupuesto de 2^32 invocaciones por clave; commit derivado con HKDF desde la clave maestra; semántica de completitud de secuencia, **no key commitment**.
- Umbral de 64 MiB configurable que solo enruta en cifrado; `chunk_size` 1 MiB; `MAX_CHUNK_SIZE` 64 MiB; `MAX_ENTRIES` 100000; ruta 4096 bytes; `MAX_FILE_SIZE` de prueba ≥ 1.3 GB más margen; espacio libre ≈2× el volumen más margen con fallo cerrado; `STREAM_MAX_FILE_SIZE` 8 GiB desde v1.2.
- Sin metadatos del sistema de archivos; rechazo de enlaces simbólicos y tipos no regulares **en carpetas**; en archivos individuales `[01]`/`[02]` la ruta se resuelve con `resolve(strict=True)` y un enlace que apunta a un archivo regular se acepta y se cifra por su destino (no hay filtro por tipo de contenido).
- Compatibilidad: `.enc` v1 (`0x0001`) con analizador separado, sin degradación ni auto-conversión; archivos nuevos `0x0002`.
- Seguridad operativa: error de autenticidad **uniforme e indistinguible**; ningún log, reporte ni configuración contiene claves, contraseñas, nonces ni etiquetas; la publicación en GitHub del incremento exige autorización expresa del CO (decisión v1.1-7, `DECISIONS.md` §32).

## 3. Estado de los hallazgos de Code Review (H-01 a H-17)

Fuente: `docs/reviews/CODE-REVIEW.md` §2 (veredicto inicial **RECHAZADO**), `docs/reviews/CODE-REVIEW-CYCLE1.md` (veredicto final **APROBADO CON CONDICIONES**, 17/17 hallazgos corregidos). Resumen inicial: 0 CRÍTICO, 3 ALTO, 7 MEDIO, 7 BAJO (17 hallazgos). Para la re-revisión del incremento v1.1 (H-1..H-7 y QA-01/03/04), `docs/reviews/V11-CODE-REVERIFY.md` emitió **APROBADO** con 4 hallazgos residuales no bloqueantes; su matriz de verificación es la referencia de los controles v1.1.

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
| H-10 | MEDIO | Permisos Windows no conformes con RF-16. | Aceptado como limitación documentada mientras la entrega sea macOS; **pendiente** para Windows. |
| H-11 | BAJO | Aserción amplia en prueba de magic. | CORREGIDO en ciclo 1, confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |
| H-12 | BAJO | Código muerto: `ensure_no_overwrite`. | CORREGIDO en ciclo 1, confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |
| H-13 | BAJO | Resolución frágil del directorio de logs. | CORREGIDO en ciclo 1 (variable de entorno), confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |
| H-14 | BAJO | Umbral de 64 MiB sin registro operativo. | Registrado en documentación y en `DECISIONS.md`; en v1.1 el umbral solo enruta al streaming activado. |
| H-15 | BAJO | Prueba de logs dependiente del estado del repositorio. | CORREGIDO en ciclo 1 (logs aislados), confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |
| H-16 | BAJO | Cobertura de aceptación parcial para sobrescritura e interrupción. | CORREGIDO en ciclo 1 (pruebas añadidas), confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |
| H-17 | BAJO | Validación de longitud de nonce delegada a la biblioteca. | CORREGIDO en ciclo 1, confirmado en `docs/reviews/CODE-REVIEW-CYCLE1.md`. |

## 4. Resultados de pruebas citados (no ejecutados en este documento)

- `docs/evidence/F3-TESTS.md` §7: `55 collected`, **53 passed, 2 skipped**, 0 failed (tras ciclo 2 de corrección de v1.0).
- `docs/evidence/V11-F3-TESTS.md` §7.2: **113 passed, 2 skipped**, exit 0 (ciclo de corrección 1 de v1.1); §7.3 RSS 37,3/37,3 MiB en 16/64 MiB.
- `docs/reviews/V11-QA-REVERIFY.md` §5: **APROBADO 13/13**; R-11 con 1,3 GiB sintéticos, 45,5 MiB de pico, hashes idénticos; R-12 `53 passed, 2 skipped` sin regresiones v1.0.
- `docs/reviews/V11-CODE-REVERIFY.md` §1 y §4: **APROBADO**, sin hallazgos bloqueantes; ejecución real `113 passed, 2 skipped`, exit 0.
- `docs/reviews/V11-SEC-FINAL-CLOSURE.md` §3 y §7: **CONDICIONES CERRADAS CON OBSERVACIONES** (5/5 hallazgos, 8/8 condiciones), **ACTIVACIÓN DE STREAMING AUTORIZADA**.
- `docs/reviews/QA-REPORT.md` §1 y V-05: recuento y motivo de los SKIP **confirmados de forma independiente** en v1.0. Veredicto **APROBADO CON CONDICIONES**.
- `docs/reviews/QA-REPORT.md` §7: 27 PASS, 0 FAIL, 2 SKIP, 1 BLOQUEADO (prueba 13 en Linux/Windows), 0 defectos críticos o altos.
- `docs/reviews/CODE-REVIEW-CYCLE1.md` §1: **APROBADO CON CONDICIONES**; 17/17 hallazgos corregidos; pytest `49 passed, 2 skipped`.
- `docs/reviews/SEC-CYCLE2-VERIFY.md`: S-01 y S-02 **CERRADOS**; sin hallazgos de seguridad abiertos que bloqueen la entrega.
- `docs/reviews/SEC-FORMAT-REVIEW.md` §1: **APROBADO CON CONDICIONES**; streaming bloqueado en el momento de esa revisión (historia de v1.0).
- `docs/evidence/F2-VERIFICATION.md` §5: `cryptography` 46.0.7 seleccionada; `PyNaCl` descartada para AES-256-GCM.
- `docs/evidence/V11-F2-VERIFICATION.md` §1-§6: `cryptography` 46.0.7, HKDF-Expand y AES-256-GCM verificados; batería de referencia 9/9; C-05 y F-12 cerrados por evidencia.
- Estado informado tras la activación: **115 pruebas, 0 SKIP** (los dos SKIP de las actas se convirtieron en pruebas activas); el recuento auditado citado arriba es el estado previo a esa conversión.

CA-08 y CA-09 disponen de actas de QA, Seguridad y Code Reviewer ciclo 1; el cierre formal se reporta al CO en `PROJECT_STATUS.md` y `docs/reports/PROJECT-CONTROL-VERIFICATION.md`.

## 5. Gobernanza

No se publica, se hace commit ni se despliega sin autorización del CO. La publicación en GitHub del incremento v1.1 requiere autorización expresa adicional (decisión v1.1-7), **no cubierta por la activación del streaming**. No se aprueba el propio trabajo, no se afirma una prueba sin evidencia citada y no se exponen claves ni secretos: todas las causas de autenticidad comparten un mensaje uniforme y ningún registro contiene material sensible. Las condiciones C1 a C5 (`docs/spec/BLACKVAULT-SPEC.md`) y las observaciones no bloqueantes del cierre v1.1 (`docs/reviews/V11-SEC-FINAL-CLOSURE.md` §5) permanecen documentadas según `DECISIONS.md` y `BLOCKERS.md`. El directorio real de fotos no ha sido cifrado en el marco de esta documentación; esa operación se realizará después y se registrará por separado.
