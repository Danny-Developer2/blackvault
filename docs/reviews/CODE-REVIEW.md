# BLACKVAULT — Revisión independiente de código (Code Reviewer, Fase 4)

**Documento:** `docs/reviews/CODE-REVIEW.md`
**Revisor:** Independent Code Reviewer — Departamento de Ingeniería (Hermes). No es el autor del código revisado.
**Fecha:** 2026-11-27
**Régimen:** SOLO LECTURA. No se modificó código, tests, documentos existentes ni configuración. Único archivo escrito: el presente acta. No se instalaron dependencias y **no se ejecutaron pruebas**: hacerlo habría escrito en `logs/blackvault.log` (ver `tests/integration/test_roundtrip.py:201-206`), lo que está fuera del régimen de esta revisión. Las afirmaciones de ejecución de otros actas se citan como documentos leídos, **no** se reproducen como ejecución propia.

**Alcance leído:**
- Arquitectura: `docs/reviews/CTO-ARCHITECTURE.md` §2-§3 (capas, regla de dependencias y árbol de directorios).
- Especificación: `docs/spec/BLACKVAULT-SPEC.md` §9, §10, §15, §18 (y trazabilidad §19 cuando fue necesaria).
- Diseño y seguridad: `docs/design/F2-STREAMING-FORMAT.md` e `docs/reviews/SEC-FORMAT-REVIEW.md` (streaming bloqueado).
- Código: la totalidad de `src/blackvault/` (`cli/`, `services/`, `core/`, `keys/`, `files/`, `integrity/`, `config/`, `errors/`, `logging/`) y de `tests/` (4 archivos de prueba + `conftest.py`).
- Contexto: `pyproject.toml`, `DECISIONS.md`, `BLOCKERS.md`, `docs/evidence/F2-VERIFICATION.md`, `docs/evidence/F3-TESTS.md` y el contenido de `logs/blackvault.log` (lectura).

**Convenciones:** `[OBSERVADO]` = cita literal, código leído o resultado de una comprobación estática realizada en esta revisión. `[SUPUESTO]` = juicio técnico del revisor no confirmado por ejecución. `[NO VERIFICADO]` = afirmación que no puede sostenerse con evidencia disponible aquí. Toda afirmación de defecto lleva cita `archivo:línea`.

---

## 1. Veredicto

**RECHAZADO.**

El núcleo criptográfico es correcto y la arquitectura es mayoritariamente fiel a la spec, pero existen tres defectos **ALTO** que incumplen requisitos confirmados (RF-05, RF-16/CA-04 y CA-10) y que impiden dar por superados CA-08 y CA-09: (H-01) la importación de la clave Base64 que la propia CLI ofrece como respaldo genera un `key_id` nuevo y hace indecriptibles los archivos anteriores; (H-02) los archivos de clave se crean con permisos por defecto y se restringen después, sin fallar si el `chmod` no funciona; (H-03) no existe README ni manifest de dependencias fijadas, por lo que CA-10 no es verificable. El veredicto puede revisarse a **APROBADO CON CONDICIONES** una vez cerrados H-01, H-02 y H-03 con evidencia.

**Estado de streaming:** conforme a lo observado, `core/streaming.py` solo contiene barreras que fallan (`src/blackvault/core/streaming.py:10-22`), sus pruebas están en SKIP justificado (`tests/unit/test_streaming.py:8-17`) y el límite de 64 MiB se rechaza con mensaje explícito (`src/blackvault/config/settings.py:15-16`, `src/blackvault/errors/exceptions.py:26-30`). Coincide con la decisión operativa de `docs/reviews/SEC-FORMAT-REVIEW.md:29-33`. **No se encontró invocación de streaming desde CLI ni servicios.**

**Resumen de severidades:** 0 CRÍTICO · 3 ALTO · 7 MEDIO · 7 BAJO · **17 hallazgos**.

---

## 2. Hallazgos

### ALTO

**H-01 — ALTO — La importación de un respaldo Base64 cambia el `key_id` y rompe la recuperación (RF-05, RF-06, decisión 6).**
- `[OBSERVADO]` La opción 03 presenta la cadena Base64 como «respaldo manual» (`src/blackvault/cli/commands/generate_key.py:13`) y la opción 04 acepta explícitamente «Ruta del respaldo o clave en Base64» (`src/blackvault/cli/commands/import_key.py:6`).
- `[OBSERVADO]` Al importar texto que no empieza por `{`, `KeyStore.import_backup` crea un material con `key_id=new_key_id()` (`src/blackvault/keys/store.py:91-98`). El `key_id` nuevo no coincide con el de la cabecera de los archivos ya cifrados, y tanto descifrado como verificación exigen igualdad (`src/blackvault/services/decryption_service.py:20-22`, `src/blackvault/integrity/verifier.py:18-19`), que termina en `AuthenticationError` genérico.
- `[OBSERVADO]` `DECISIONS.md:27` define el respaldo como «exportación Base64» y `docs/spec/BLACKVAULT-SPEC.md:126-127` (RF-05/RF-06) exige recuperación y asociación por ID. La prueba de ida y vuelta usa solo el sobre JSON (`tests/integration/test_roundtrip.py:184-193`), por lo que no cubre esta ruta.
- Impacto: el material de clave se conserva, pero los archivos cifrados previamente dejan de ser recuperables por la CLI. `[SUPUESTO]` El impacto operativo para un usuario que guardó únicamente el Base64 es equivalente a pérdida de datos.
- **Corrección recomendada (no aplicada):** incluir siempre el `key_id` en el formato de respaldo (sobre JSON o una codificación `id:base64` validada); si se admite Base64 literal sin ID, exigir al usuario el ID original y rechazar la importación si no se proporciona. Añadir una prueba de ida y vuelta «cifrar → exportar Base64 → importar como texto → descifrar el archivo original».

**H-02 — ALTO — Ventana de exposición y fallo silencioso al aplicar permisos a claves (RF-16, CA-04).**
- `[OBSERVADO]` `KeyStore.save` escribe la clave con `destination.write_text(...)` y solo después llama a `restrict(destination)` (`src/blackvault/keys/store.py:38-39`); lo mismo ocurre en `export` (`src/blackvault/keys/store.py:106-107`).
- `[OBSERVADO]` `restrict` ignora cualquier `OSError` (`src/blackvault/keys/permissions.py:6-13`); `is_restricted` devuelve `False` en Windows (`src/blackvault/keys/permissions.py:25-27`).
- `[OBSERVADO]` `docs/spec/BLACKVAULT-SPEC.md:271` exige permisos «aplicados desde la creación del archivo para evitar una ventana de exposición» y `docs/reviews/CTO-ARCHITECTURE.md:270` repite la exigencia.
- `[SUPUESTO]` Con el umask habitual, el archivo queda legible por otros usuarios durante la ventana entre `write_text` y `chmod`; la magnitud depende del umask real, no verificado aquí. Lo que sí es verificable es el orden de las operaciones y la supresión del error.
- **Corrección recomendada (no aplicada):** crear el archivo con `os.open(..., O_CREAT|O_EXCL, 0o600)` o `tempfile.mkstemp` (ya usado en `src/blackvault/files/safe_write.py:24`) y renombrar; propagar `OSError` de `chmod` como error de la operación en lugar de `pass`; documentar explícitamente la limitación de ACL en Windows.

**H-03 — ALTO — No hay README ni dependencias fijadas en el manifest: CA-10 no es verificable.**
- `[OBSERVADO]` El directorio raíz contiene `BLOCKERS.md`, `DECISIONS.md`, `PROJECT_STATUS.md`, `TASK_BOARD.md` y `pyproject.toml`, pero **no** `README.md`.
- `[OBSERVADO]` `pyproject.toml:1-16` declara metadatos y `pytest`, pero no tiene sección `dependencies` ni versiones fijadas; las versiones reales solo aparecen en el acta `docs/evidence/F2-VERIFICATION.md:56,79-88`.
- `[OBSERVADO]` `docs/spec/BLACKVAULT-SPEC.md:322` (CA-10) exige nueve contenidos mínimos del README y ejecución desde entorno limpio siguiéndolo; `docs/reviews/CTO-ARCHITECTURE.md:92` lo incluye en el árbol obligatorio.
- Impacto: `[SUPUESTO]` un entorno limpio no puede reconstruir la instalación con `pip install .`; la condición C1 quedó documentada en un acta, pero no es reproducible desde el repositorio.
- **Corrección recomendada (no aplicada):** añadir `README.md` con los nueve apartados de CA-10 y fijar `cryptography==46.0.7`, `rich==14.2.0`, `pytest==8.4.2` (y transitivas si se desea reproducibilidad total) en `pyproject.toml` o archivo de requirements/lock.

### MEDIO

**H-04 — MEDIO — Sobrescritura silenciosa y escritura no atómica de archivos de clave (RF-10, RNF-05).**
- `[OBSERVADO]` `KeyStore.save` usa `destination.write_text(...)` directamente sobre `<key_id>.key` sin comprobar existencia (`src/blackvault/keys/store.py:32-40`), y `import_backup` siempre invoca `save` (`src/blackvault/keys/store.py:99`). Importar un sobre con un ID ya presente reemplaza el archivo sin confirmación.
- `[OBSERVADO]` La escritura segura con temporal + `os.replace` existe solo para salidas de cifrado/descifrado (`src/blackvault/files/safe_write.py:19-47`), no para claves.
- **Corrección recomendada (no aplicada):** reutilizar `AtomicWriter` para claves y rechazar la importación si el ID ya existe salvo confirmación explícita, o exigir sobrescritura intencionada con bandera.

**H-05 — MEDIO — La CLI depende directamente de la capa `keys/`, vulnerando la regla de capas.**
- `[OBSERVADO]` `src/blackvault/cli/menu.py:6` importa `from ..keys.store import KeyStore` y lo instancia en `build_context` (`src/blackvault/cli/menu.py:54-55`).
- `[OBSERVADO]` `docs/reviews/CTO-ARCHITECTURE.md:46` permite a `cli/` depender solo de `services/`, `errors/`, `logging/` y `config/`; `docs/spec/BLACKVAULT-SPEC.md:168-169` refuerza la dependencia unidireccional hacia servicios.
- `[OBSERVADO]` La comprobación estática existente cubre solo cripto/`core` (`tests/acceptance/test_cli.py:54-62`), por lo que no detecta esta violación.
- **Corrección recomendada (no aplicada):** mover la construcción de `KeyStore` a `KeyService` (p. ej. `KeyService.with_default_store()`) o inyectar el servicio desde una fábrica en `services/`, y ampliar la prueba estática a imports de `..keys`, `..files`, `..integrity` y `..core`.

**H-06 — MEDIO — Errores distinguibles entre manipulación de longitud y fallo de autenticación (C-08, RNF-13).**
- `[OBSERVADO]` `split_file` lanza `TruncatedFileError` si el cuerpo es más corto que `plaintext_len + 16` y `InvalidFormatError` si es más largo (`src/blackvault/integrity/format.py:91-101`), con mensajes distintos (`src/blackvault/errors/exceptions.py:62-73`) frente al mensaje genérico de `AuthenticationError` (`src/blackvault/errors/exceptions.py:76-79`).
- `[OBSERVADO]` `docs/reviews/SEC-FORMAT-REVIEW.md:151` (C-08) exige confirmación documentada de que el error es indistinguible entre clave incorrecta, manipulación, índice y commit; el diseño lo exige en `docs/design/F2-STREAMING-FORMAT.md:281-282`.
- `[SUPUESTO]` La diferencia revela que el campo de longitud (público, no cifrado) fue alterado, no material de clave; es una fuga de causa, no de secreto.
- **Corrección recomendada (no aplicada):** unificar todos los fallos posteriores al parseo de cabecera en `AuthenticationError`, conservando `UnsupportedVersionError` solo para rechazo explícito de versión; añadir prueba de no divergencia de mensaje entre clave incorrecta, cabecera manipulada y cuerpo truncado.

**H-07 — MEDIO — No se rechazan los bits reservados de `flags`.**
- `[OBSERVADO]` `parse_header` comprueba únicamente `flags & 0x01` (`src/blackvault/integrity/format.py:73`), por lo que `flags = 0x02..0xFF` se aceptan.
- `[OBSERVADO]` El formato declara «bits 1-7 reservados a 0» (`docs/design/F2-STREAMING-FORMAT.md:62,73`) y Seguridad lo registró como F-09 con remediación de comparación estricta (`docs/reviews/SEC-FORMAT-REVIEW.md:131`).
- **Corrección recomendada (no aplicada):** comparar `flags` exactamente con `0x00` en modo de operación única y rechazar cualquier otro valor como formato no soportado; añadir prueba parametrizada para `0x02`, `0x80`, `0xFF`.

**H-08 — MEDIO — Redacción excesiva que elimina la trazabilidad de eventos de clave.**
- `[OBSERVADO]` El filtro sustituye **todo** el mensaje cuando el payload contiene un término prohibido (`src/blackvault/logging/secure_logger.py:14-17,28-32`). La regex `key(?!_id)` coincide con el nombre de evento `key_generated`, `key_imported` y `key_exported` emitidos en `src/blackvault/services/key_service.py:17,28,37`.
- `[OBSERVADO]` `logs/blackvault.log:3,9,10,12,24-34,...` contiene múltiples líneas `[REDACTADO: campo sensible omitido]`. Comprobación estática realizada en esta revisión: los payloads de esos tres eventos coinciden con la regex; los de `encrypt_ok`/`verify_ok` no.
- Impacto: la redacción es segura (fail-closed), pero se pierde la auditoría de generación/importación/exportación exigida por CA-04 y por el propio diseño (`docs/design/F2-STREAMING-FORMAT.md:287`).
- **Corrección recomendada (no aplicada):** aplicar la redacción campo por campo en `log_event` antes de serializar, y usar nombres de evento sin el término prohibido (p. ej. `material_created`), conservando `key_id` por allowlist.

**H-09 — MEDIO — Evidencia agregada, no por caso, y sin el árbol exigido.**
- `[OBSERVADO]` `docs/evidence/` contiene solo `F2-VERIFICATION.md` y `F3-TESTS.md`; no existen `tests/evidence/` ni `tests/fixtures/` (`docs/reviews/CTO-ARCHITECTURE.md:161-162` los prevé).
- `[OBSERVADO]` `docs/spec/BLACKVAULT-SPEC.md:350` exige por caso «comando ejecutado, entrada, salida observada, código de salida, SO y versión real de dependencias». `F3-TESTS.md:31-50` registra una única salida de pytest con 34 pases y 2 skips; no registra salida/código de salida por cada uno de los 13 casos.
- `[OBSERVADO]` El recuento de la evidencia es coherente con el código: 36 funciones `test_*` contadas estáticamente (4 aceptación + 19 integración + 11 unitarias + 2 skip), coincidente con `docs/evidence/F3-TESTS.md:39-49`. **No se afirma aquí que esas pruebas se hayan ejecutado en esta revisión.**
- **Corrección recomendada (no aplicada):** generar `tests/evidence/<SO>/<caso>/` con comando, stdin, stdout/stderr y código de salida por caso, o vincular cada caso del acta F3 a su identificador de prueba con evidencia individual.

**H-10 — MEDIO — Permisos Windows no conformes con RF-16 (aceptado como limitación, no documentado al usuario).**
- `[OBSERVADO]` `permissions.py:8-9` usa `os.chmod` en Windows (que no establece una ACL de solo propietario) y `is_restricted` devuelve `False` (`src/blackvault/keys/permissions.py:25-27`).
- `[OBSERVADO]` `docs/spec/BLACKVAULT-SPEC.md:136` exige ACL de solo propietario; `DECISIONS.md:23` limita la primera entrega a macOS, por lo que hoy no es bloqueante, pero `docs/spec/BLACKVAULT-SPEC.md:322` (CA-10, apartado 9) exige documentar limitaciones conocidas y no hay README (H-03).
- **Corrección recomendada (no aplicada):** implementar ACL con `win32security`/`icacls` para Windows o documentar la limitación en README y `BLOCKERS.md` hasta la entrega posterior.

### BAJO

**H-11 — BAJO — Aserción demasiado amplia en prueba de magic.**
- `[OBSERVADO]` `tests/unit/test_format.py:57-60` usa `pytest.raises(Exception)`, que pasaría aunque se lanzara `TypeError` por un cambio de firma.
- **Corrección recomendada:** `pytest.raises(InvalidFormatError)` importando la excepción concreta.

**H-12 — BAJO — Código muerto: `ensure_no_overwrite`.**
- `[OBSERVADO]` `src/blackvault/files/paths.py:21-25` define la función y no es referenciada en `src/` ni `tests/` (búsqueda estática). La comprobación real vive en `src/blackvault/files/safe_write.py:22,41`.
- **Corrección recomendada:** eliminarla o usarla desde `AtomicWriter` para evitar dos políticas de sobrescritura divergentes.

**H-13 — BAJO — Resolución frágil del directorio de logs en instalaciones.**
- `[OBSERVADO]` `src/blackvault/config/settings.py:28-30` calcula `logs` como `parents[3]` del archivo instalado. En un paquete instalado vía pip esa ruta apunta al directorio de instalación, no al proyecto.
- **Corrección recomendada:** permitir `BLACKVAULT_LOG_DIR` o usar directorio de datos del usuario, con valor por defecto documentado.

**H-14 — BAJO — Umbral de 64 MiB sin registro operativo.**
- `[OBSERVADO]` `src/blackvault/config/settings.py:15-16` afirma «Nivel 2: 64 MiB», pero `DECISIONS.md:30-34` no registra ese valor; `docs/spec/BLACKVAULT-SPEC.md:158` (RNF-12) lo deja pendiente de medición.
- **Corrección recomendada:** registrar el valor y su justificación en `DECISIONS.md` o eliminar la etiqueta «Nivel 2» del comentario.

**H-15 — BAJO — Prueba de logs dependiente de estado global del repositorio.**
- `[OBSERVADO]` `tests/integration/test_roundtrip.py:201-206` lee `logs/blackvault.log` del árbol del proyecto; la ejecución de la batería modifica ese archivo (evidencia: múltiples bloques repetidos en `logs/blackvault.log:4-95`).
- **Corrección recomendada:** redirigir el log a `tmp_path` mediante variable de entorno (ver H-13) y comprobar solo el archivo aislado.

**H-16 — BAJO — Cobertura de aceptación parcial para sobrescritura e interrupción.**
- `[OBSERVADO]` `tests/acceptance/test_cli.py` contiene 4 pruebas (banner/opción 09/opción 03/regla estática); la confirmación interactiva de sobrescritura (`src/blackvault/cli/commands/encrypt.py:24-31`, `decrypt.py:20-27`) y la interrupción real del flujo no se ejercitan a nivel CLI. `tests/unit/test_format.py:82-92` simula una excepción solo en `AtomicWriter`.
- `[SUPUESTO]` La lógica parece correcta, pero la evidencia no cubre la secuencia completa exigida por las pruebas 10 y 11 del BRIEF.
- **Corrección recomendada:** añadir pruebas de CLI con stdin que responda «s»/«n» a la confirmación y una prueba que interrumpa el cifrado y verifique ausencia de `.part` y de salida final.

**H-17 — BAJO — Validación de nonce delegada sin comprobación explícita en la fachada.**
- `[OBSERVADO]` `src/blackvault/core/aead.py:9-13` valida longitud de clave pero no la de `nonce`/`aad`; `AESGCM` lanza `ValueError` si el nonce no tiene 12 bytes. Los llamadores actuales usan `core.nonce.new_nonce()` (`src/blackvault/services/encryption_service.py:19`), por lo que no se ha observado un fallo real.
- **Corrección recomendada:** validar `len(nonce) == settings.NONCE_LEN` en `aead.encrypt`/`decrypt` y convertirlo en `InvalidFormatError`, para mantener la frontera de `core/` libre de excepciones de biblioteca.

---

## 3. Puntos fuertes

1. **Criptografía correcta y centralizada.** `src/blackvault/core/aead.py:9-24` usa `AESGCM` con clave de 32 B validada (`settings.KEY_LEN`, `config/settings.py:9`), nonce de 12 B generado por `os.urandom` por operación (`core/nonce.py:7-16`, `services/encryption_service.py:19`) y etiqueta de 16 B gestionada por la biblioteca; `InvalidTag` se traduce a error genérico sin causa (`aead.py:22-24`).
2. **Cabecera canónica y AAD byte a byte.** `src/blackvault/integrity/format.py:43-88` construye 57 bytes en orden fijo, valida magic, versión, suite, `nonce_len`, `metadata_len` y `header_len`, y guarda los bytes exactos leídos en `Header.raw` (línea 36) para usarlos como AAD (`services/encryption_service.py:20`, `services/decryption_service.py:22`, `integrity/verifier.py:20`). No se regenera el AAD desde valores interpretados.
3. **Clave nunca viaja en el archivo cifrado**; solo el `key_id` (`integrity/format.py:75`, `services/encryption_service.py:20`). Metadatos sin material secreto (`src/blackvault/keys/key.py:27-34`).
4. **Base64 estricto con doble comprobación** (longitud y re-codificación canónica) en `src/blackvault/keys/codec.py:15-28`.
5. **Salida de archivos con temporal en el mismo directorio, `fsync`, `os.replace` y limpieza garantizada** en `src/blackvault/files/safe_write.py:19-66`; la salida descifrada se crea solo después de verificar la etiqueta (`services/decryption_service.py:22-25`).
6. **Streaming correctamente bloqueado** (`core/streaming.py:10-22`, `tests/unit/test_streaming.py:8-17`, `config/settings.py:18`), coherente con `docs/reviews/SEC-FORMAT-REVIEW.md:29-33` y con la decisión registrada en `DECISIONS.md:26`.
7. **Regla dura de CLI sin cripto verificada estáticamente**: `tests/acceptance/test_cli.py:54-62` y comprobación adicional de esta revisión (`grep` sobre `src/blackvault/cli/**/*.py` sin coincidencias de `cryptography`, `AESGCM` ni imports de `core`). Los comandos son adaptadores delgados que delegan en servicios.
8. **Manejo de errores sin traceback**: `src/blackvault/cli/menu.py:87-97` captura `BlackVaultError` y `Exception`, mostrando mensajes genéricos; `src/blackvault/errors/exceptions.py:1-5` prohíbe explícitamente material de clave en mensajes.
9. **Advertencias en el momento correcto**: previa al cifrado y confirmación en `cli/commands/encrypt.py:15-18`; exposición de clave antes de mostrarla en `cli/commands/generate_key.py:8-13` y antes de exportar en `export_key.py:14-18`.
10. **Pruebas con datos sintéticos y aislamiento por `tmp_path`** (`tests/conftest.py:27-41`); skips de streaming justificados, no simulados. El recuento documentado (36/34/2) coincide con las funciones de prueba existentes.
11. **Sin secretos en configuración** (`config/settings.py:1-30`) y allowlist de campos de log (`logging/secure_logger.py:18-21`), con redacción fail-closed (aunque excesiva, H-08).

---

## 4. Distinción explícita OBSERVADO / SUPUESTO / NO VERIFICADO

- **OBSERVADO:** todos los hallazgos H-01 a H-17 incluyen cita `archivo:línea` o resultado de búsqueda/lectura estática. En particular: orden de `write_text`→`restrict` (H-02), import `KeyStore` en la CLI (H-05), bits de `flags` (H-07), líneas redactadas reales en el log (H-08), ausencia de README y de `dependencies` (H-03), y recuento de 36 funciones de prueba.
- **SUPUESTO:** el umask concreto que haría legible la clave durante la ventana (H-02); la equiparación a pérdida de datos para el usuario que solo conservó Base64 (H-01); la imposibilidad práctica de instalación limpia (H-03); la relevancia explotable de la diferencia de mensajes (H-06); la corrección lógica de los flujos de CLI no ejercitados (H-16); la ausencia de fallo real por nonce inválido (H-17).
- **NO VERIFICADO:** ejecución de la batería de pruebas en esta revisión; comportamiento en Linux/Windows; rendimiento con archivos de 64 MiB; dictamen criptográfico de streaming (permanecen abiertos F-01 a F-12 de `docs/reviews/SEC-FORMAT-REVIEW.md`). Las afirmaciones «34 passed, 2 skipped» y «cryptography 46.0.7» se citan de `docs/evidence/F3-TESTS.md` y `docs/evidence/F2-VERIFICATION.md` como documentos leídos, **no** como resultados reproducidos aquí.

---

## 5. Condiciones para elevar el veredicto

1. Cerrar H-01, H-02 y H-03 con código/documentación y evidencia citada.
2. Cerrar H-04 a H-10, o registrar cada una como limitación aceptada con responsable y fecha en `DECISIONS.md`/`BLOCKERS.md`.
3. Mantener streaming bloqueado hasta que C-01 a C-08 de `docs/reviews/SEC-FORMAT-REVIEW.md` estén cerradas; esta revisión no habilita CA-07 ni la prueba 9.
4. No dar por superados CA-08 ni CA-09 sin nueva revisión que verifique las correcciones.

**Cierre:** este acta es una revisión independiente en modo solo lectura. No aprueba el propio trabajo del autor, no modifica código, no ejecuta pruebas y no sustituye la aprobación del CO ni los dictámenes de QA y Seguridad.
