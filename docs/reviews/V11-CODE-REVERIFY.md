# BLACKVAULT v1.1 — Re-revisión independiente de código (Code Review)

**Documento:** `docs/reviews/V11-CODE-REVERIFY.md`
**Revisor:** Independent Code Reviewer — Departamento de Ingeniería (Hermes)
**Fecha:** 2026-11-27 (CST, UTC-06:00)
**Objeto:** Re-revisión del código tras el ciclo 1 de corrección de `docs/reviews/V11-CODE-REVIEW.md` (H-1..H-7) y de QA-01/03/04. Árbol de trabajo sin commit (`HEAD` = `e750792` v1.0.0).
**Régimen:** **SOLO LECTURA.** No se modificaron fuentes, tests, spec, decisiones ni actas de revisión previas. Único archivo escrito: el presente acta. Se ejecutaron `pytest -q` y el test de memoria con `-s` como verificación funcional autorizada; el propio `conftest.py` regeneró sus artefactos automáticos bajo `tests/evidence/darwin/` (mecanismo del arnés, sin edición manual).

**Documentos leídos íntegramente:** `docs/reviews/V11-CODE-REVIEW.md` (H-1..H-7), `docs/evidence/V11-F3-TESTS.md` (especialmente §7 «Ciclo de correccion 1»).
**Código leído:** `src/blackvault/integrity/verifier.py`, `integrity/format.py`, `core/streaming.py`, `core/nonce.py`, `errors/exceptions.py`, `config/settings.py`, `services/verification_service.py`, `services/folder_service.py`, `files/io_stream.py`, `__init__.py`, adaptadores CLI y tests `test_v11_core.py`, `test_v11_streaming.py`, `test_v11_streaming_memory.py`, `test_v11_folder.py`.
**Convenciones:** `[VERIFICADO]` = comprobado por lectura con cita `archivo:linea` o ejecución real. `[CORREGIDO]` = hallazgo del ciclo anterior cerrado con evidencia. `[PARCIAL]` / `[ABIERTO]` = permanecen total o parcialmente. `[RESIDUAL]` = observación nueva no bloqueante.

---

## 1. Veredicto

**APROBADO.**

Los siete hallazgos H-1..H-7 y QA-01/03/04 están **CORREGIDOS** con cita directa. La condición que el acta anterior imponía para el pase (`V11-CODE-REVIEW.md:203`: «resolver H-1 y H-2; atender H-3 antes de cerrar C-06; H-4 requiere decisión de gobernanza; H-5..H-7 son mejoras de robustez») se satisface íntegramente. La batería real devuelve **113 passed, 2 skipped, exit 0**, y la medición RSS independiente confirma crecimiento plano (37,3 → 37,1 MiB al cuadruplicar el volumen). No hay CRÍTICOS, ni fallo criptográfico demostrado, ni regresión de la barrera.

Se registran **4 hallazgos residuales** (§3), ninguno bloqueante: uno de memoria en la ruta [06] (fuera del alcance citado de H-2), uno de indirectez en el test de H-7, uno de gobernanza sobre `authenticate_stream_bytes`, y uno de verificación pendiente a 1,3 GiB. No modifican el veredicto, pero se documentan para el cierre formal de C-03/C-06 por Seguridad.

---

## 2. Matriz de verificación

| ID | Estado | Evidencia con cita |
|---|---|---|
| **H-1** (verificación [06] no autenticaba) | **CORREGIDO** | `verify_v2()` ejecuta la autenticación completa: `src/blackvault/integrity/verifier.py:37-46` (llamada en `:45` a `core.streaming.authenticate_stream_bytes`), que valida **todas** las etiquetas en `core/streaming.py:239-243` y el `commit_tag` en `:244`, con `sink=None` (`:301`) que descarta el plaintext. `VerificationService` pasa la clave en `services/verification_service.py:22`. Test de ciphertext manipulado: `tests/integration/test_v11_folder.py:193-209` — byte modificado en `:202`, rechazo en `verify_v2` (`:206-207`) y en [06] vía servicio (`:208-209`); el caso válido exige `valid=True` y «Integridad y autenticidad» (`:197-199`). |
| **H-2 / QA-01** (volumen completo en memoria) | **CORREGIDO** | `core/streaming.py:15-19` documenta el motor por iterador/sumidero; `encrypt_stream_to_file` (`:173-192`) y `decrypt_stream_to_file` (`:268-285`) hacen E/S real por chunk y solo promueven tras verificar todo; `_authenticate_stream` (`:222-245`) usa `sink` incremental; `integrity/format.py:275-310` (`StreamBodyReader`) lee **un registro a la vez**, sin listas. `services/folder_service.py:117-151`: 1ª pasada solo hashes, `payload_parts()` generador en `:138-143`, cifrado directo en `:146-151`, sin `contents` ni `join` del volumen; descifrado a temporal incremental en `:174-223` con `write_file_stream` en `:211-216`. Evidencia §7.3: `V11-F3-TESTS.md:128-140` (37,3 MiB plano en 16/64 MiB). Medición independiente de este revisor: 16 MiB 37,3 MiB / 64 MiB 37,1 MiB, delta −0,2 MiB. Test de escalado `tests/unit/test_v11_streaming_memory.py:60-79` (crecimiento < 16 MiB, pico < 320 MiB). |
| **H-3** (oráculo de clasificación al manipular contador) | **CORREGIDO** | Eliminada la comprobación temprana sobre campo autenticado: `core/streaming.py:234-236` («NO hay comprobación temprana de `start + chunk_count`»). `build_nonce` puede lanzar `InvalidFormatError`, pero `_open_chunk` (`:195-206`, conversión en `:198-201`) y `_verify_commit` (`:209-219`, `:217-218`) lo convierten en `AuthenticationError`. Mensaje uniforme `errors/exceptions.py:84-87`, distinto del operativo `:92-95`. Test: `tests/unit/test_v11_streaming.py:175-201`, caso de nonce manipulado en `:190-195` (offset 41) y aserción de un único mensaje en `:200-201`. |
| **H-4** (invocación desde el servicio con barrera baja; E/S de fuentes) | **CORREGIDO** | Barrera en la frontera del servicio: `services/folder_service.py:49-52`, invocada en `:105` **antes** de `walk_folder` (`:110`) y en `:158` antes de leer el contenedor (`:159`). Test `tests/integration/test_v11_folder.py:212-227`: con barrera baja se sustituyen `walk_folder` e `iter_source_chunks` por centinelas (`:222-223`) y se asevera `touched == []` (`:227`). |
| **H-5** (space check fail-open) | **CORREGIDO** | `services/folder_service.py:55-66`: `shutil.disk_usage` en `:62`, `except OSError` → `UnsupportedFormatError` en `:63-64`; insuficiencia también falla cerrado en `:65-66`. Test `tests/integration/test_v11_folder.py:230-241`: `OSError` inyectado en `:235-238`, rechazo en `:239-240` y sin contenedor generado (`:241`). |
| **H-6** (mensaje con extensión v1 en v2) | **CORREGIDO** | `errors/exceptions.py:73-75`: `InvalidFormatError.default_message = "El archivo no tiene un formato de cifrado válido."` (neutro, sin `.enc`). Sin regresiones en la batería; no se añadió test dedicado (véase R-2). |
| **H-7** (ventana de truncado no atómico) | **CORREGIDO** | `core/nonce.py:151-173`: `mkstemp` en el mismo directorio (`:156-158`), `fchmod` (`:160`), escritura + `fsync` (`:161-164`), `os.replace` atómico (`:165`), limpieza del temporal en fallo (`:166-171`) y `fsync` de directorio (`:172`, implementado en `:32-43`). Test `tests/unit/test_v11_core.py:202-215`: valor persistido `3` (`:210`), sin temporales huérfanos (`:211`), continuidad `3 → 5` (`:213-215`). |
| **QA-03** (versión) | **CORREGIDO** | `src/blackvault/config/settings.py:6` `VERSION = "1.1.0"`; `src/blackvault/__init__.py:2` `__version__ = "1.1.0"`. Confirmado en ejecución: `VERSION=1.1.0` (`V11-F3-TESTS.md:144-147`). |
| **QA-04** (mensaje de `StreamingNotApprovedError`) | **CORREGIDO** | `errors/exceptions.py:34-40`: «El modo streaming de v1.1 está pendiente de la aprobación de Seguridad; permanece bloqueado en el producto.» Ya no niega la existencia del código v1.1. |
| **Barrera / `require_approval`** (punto 9) | **CORREGIDO / INTACTO** | `settings.py:22` `STREAMING_APPROVED = False`. `core/streaming.py:42-44` define la barrera; sitios de llamada en `:161`, `:183`, `:256`, `:274` (primero en las cuatro operaciones), confirmado por `grep`. `V11-F3-TESTS.md:148-156` detalla que `authenticate_stream_bytes` no la invoca por ser solo lectura (véase R-3). Tests: `test_v11_streaming.py:204-209` y `test_v11_folder.py:49-52`. |
| **CLI sin `core/` ni `cryptography`** (punto 9) | **CORREGIDO** | Auditoría AST independiente de este revisor sobre los 18 archivos de `src/blackvault/cli`: **0 imports prohibidos**. Adaptadores delgados `cli/commands/encrypt_folder.py:2-4` y `decrypt_folder.py:2-4` (solo errores, prompts y renderer); `cli/menu.py:5-16` importa servicios, no `core/`. Verificación estática en `tests/integration/test_v11_folder.py:244-255`. |
| **113 passed / 2 skipped reales** (punto 9) | **CORREGIDO** | Ejecución real de este revisor: `.venv/bin/python -m pytest -q`, `exit_code = 0`, `113 passed, 2 skipped in 6.59s`; SKIP en `tests/unit/test_streaming.py:11` y `:16` con motivo «pendiente de aprobación de Seguridad». Coincide con `V11-F3-TESTS.md:113-126`. Detalle: 108 pruebas previas + 5 nuevas (H-1, H-4, H-5, H-7, escalado) + 1 caso ampliado (H-3) = 113. |

---

## 3. Hallazgos residuales (no bloqueantes)

### R-1 — MEDIO — La ruta [06] sigue materializando el contenedor completo en RAM

**Citas:** `services/verification_service.py:19` (`read_bounded(original, limit=2 * settings.STREAM_MAX_FILE_SIZE)` → 4 GiB por defecto), `files/io_stream.py:8-18` (`read_bytes()` en `:15`), `core/streaming.py:301` (`io.BytesIO(bytes(blob))`).

La autenticación en sí es incremental (`StreamBodyReader`), pero la entrada ya reside entera en memoria antes de empezar. Verificar un `.bvault` de 1,3 GiB exige ~1,3 GiB de RAM. **No invalida H-1** (la corrección pedida era autenticidad, no memoria) y **no está en el alcance citado de H-2** (`core/streaming.py` y `folder_service.py`, ambos corregidos), pero es la misma Familia RNF-14 en la frontera [06]. Recomendación: variante `authenticate_stream_file` que lea del archivo con `StreamBodyReader`, o documentar [06] como operación no streaming. `[RESIDUAL]`

### R-2 — BAJO — El test de H-7 comprueba postcondiciones, no el mecanismo atómico

**Cita:** `tests/unit/test_v11_core.py:202-215` verifica valor persistido y ausencia de temporales, pero no intercepta `os.fsync`, `os.replace` ni `_fsync_dir`. La lectura de código (`core/nonce.py:156-172`) confirma el mecanismo, por lo que H-7 se declara CORREGIDO;Únicamente se señala que la prueba no lo demostraría si se regrediera. Recomendación: añadir un `monkeypatch` espía sobre `os.replace`/`os.fsync`. `[RESIDUAL]`

### R-3 — BAJO / gobernanza — `authenticate_stream_bytes` no invoca la barrera

**Cita:** `core/streaming.py:288-301` (docstring en `:291-293`), registrado en `V11-F3-TESTS.md:156`. Es operación de solo lectura y no entrega plaintext, pero ejecuta autenticación GCM de `core/` desde un servicio. No es un defecto funcional y la decisión está documentada; se recomienda que Seguridad la acknowledge explícitamente al cerrar C-06. `[RESIDUAL]`

### R-4 — INFORMATIVO — Escalado RSS verificado solo hasta 64 MiB

**Citas:** `V11-F3-TESTS.md:128-140` y medición propia (16/64 MiB); test `tests/unit/test_v11_streaming_memory.py:60-79`. El modelo O(chunk_size) es compatible con lo observado, pero **no se midió 1,3 GiB**; la verificación formal de CA-V11-07/C-03 sigue pendiente. No afecta a C-06. `[RESIDUAL]`

---

## 4. Ejecución real registrada

```console
$ cd <HOME>/Desktop/BlackVault
$ .venv/bin/python -m pytest -q
..................................................................ss.... [ 62%]
...............................................                              [100%]
=========================== short test summary info ============================
SKIPPED [1] tests/unit/test_streaming.py:11: pendiente de aprobación de Seguridad
SKIPPED [1] tests/unit/test_streaming.py:16: pendiente de aprobación de Seguridad
113 passed, 2 skipped in 6.59s
EXIT=0
```

```console
$ .venv/bin/python -m pytest -q -s tests/unit/test_v11_streaming_memory.py
[MEDICIÓN RSS REAL] 16 MiB: 37.3 MiB | 64 MiB: 37.1 MiB | delta: -0.2 MiB (volumen x4, chunk_size=1 MiB)
.
1 passed in 1.72s
EXIT=0
```

---

## 5. Conclusión sobre C-06

C-06 exige parseo canónico, AAD desde bytes leídos, máscara estricta de `flags`, ausencia de re-salida antes de verificar y errores uniformes (`V11-SEC-DESIGN-DECISION.md:145`). Los cinco controles siguen satisfechos en el núcleo y las **dos objeciones que impedían cerrarla** (`V11-CODE-REVIEW.md:195`: H-1 y H-3) están resueltas: [06] autentica etiquetas y commit antes de reportar `valid=True` (`verifier.py:45`; `streaming.py:239-244`), y el contador manipulado converge en `AuthenticationError` (`streaming.py:234-236,198-201,217-218`; `test_v11_streaming.py:190-201`), con mensaje único (`exceptions.py:84-87`).

Desde la perspectiva de este Code Review, **C-06 queda técnicamente satisfecha y sin objeciones pendientes**. El cierre formal compete a Seguridad (dictamen `:145`, `:160`); esta acta recomienda cerrarla con el reconocimiento explícito de R-3. C-03/CA-V11-07 permanece fuera de C-06 y supeditada a la medición a 1,3 GiB (R-4).

---

## 6. Declaración final

No se modificaron fuentes, tests, spec, `DECISIONS.md` ni actas de revisión. No se cifró el directorio real de fotos. No se activó la barrera en el producto. Se ejecutaron `pytest -q` y el test de memoria con `-s` (registros reales en §4). Las recomendaciones de §3 **no han sido aplicadas**.

**Veredicto: APROBADO.** H-1..H-7 y QA-01/03/04: CORREGIDOS. Hallazgos residuales: 4, ninguno bloqueante. Puerta F1-05 y cierre de condiciones de Seguridad siguen siendo competencia del CO y de Seguridad, respectivamente.
