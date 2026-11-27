# BLACKVAULT — Auditoría de seguridad del código implementado (Fase 4)

**Documento:** `docs/reviews/SEC-CODE-REVIEW.md`
**Revisor:** Cybersecurity Engineer — Departamento de Ingeniería (Hermes). No es el autor del código auditado.
**Fecha:** 2026-11-27
**Fase:** 4/4 — auditoría de seguridad de la implementación real (no del diseño).
**Régimen:** SOLO LECTURA sobre el repositorio. No se modificó código, tests, documentos existentes ni configuración. Único archivo escrito en el repositorio: el presente acta. No se instaló nada. Las sondas funcionales se ejecutaron con `PYTHONPATH=src` y `BLACKVAULT_LOG_DIR`/`BLACKVAULT_KEYSTORE` apuntando a directorios temporales fuera del proyecto (`$TMPDIR`); no se ejecutó la batería `pytest` porque el hook de `tests/conftest.py:34-78` reescribe `tests/evidence/darwin/`, lo que violaría el régimen de solo lectura.

**Alcance leído íntegramente:**
- `docs/reviews/SEC-FORMAT-REVIEW.md` (dictamen de formato; streaming bloqueado), `docs/spec/BLACKVAULT-SPEC.md` §15, `docs/reviews/CODE-REVIEW.md`, `docs/evidence/F2-VERIFICATION.md`, `docs/evidence/F3-TESTS.md` (incluido el ciclo de corrección 1 de la sección 6).
- No existe `docs/reviews/CODE-REVIEW-CYCLE1.md` en el repositorio; las correcciones del ciclo 1 están documentadas en `docs/evidence/F3-TESTS.md:91-116`.
- Todo `src/blackvault/` (`cli/`, `services/`, `core/`, `keys/`, `files/`, `integrity/`, `config/`, `errors/`, `logging/`), `tests/conftest.py`, `tests/unit/test_streaming.py`, `pyproject.toml`, `README.md`, `DECISIONS.md`, `BLOCKERS.md`, `CHANGELOG.md` y `logs/blackvault.log` (150 líneas, leído sin imprimir secretos).

**Convenciones:** `[OBSERVADO]` = código leído o resultado de comprobación estática/sonda realizada en esta auditoría. `[SUPUESTO]` = juicio técnico no confirmado por ejecución. `[NO VERIFICADO]` = afirmación que no puede sostenerse con evidencia disponible aquí.

---

## 1. Veredicto

**APROBADO CON CONDICIONES.**

La implementación real respeta los ocho puntos obligatorios de esta auditoría en su núcleo criptográfico: AES-256-GCM con parámetros correctos, cabecera canónica y AAD byte a byte, claves CSPRNG con 0600 desde la creación y respaldo con ID preservado, errores criptográficos uniformes, escritura atómica con limpieza, redacción de logs campo por campo, streaming bloqueado sin invocación y gobernanza sin secretos ni publicación. No se ha encontrado ningún hallazgo CRÍTICO ni ALTO, ni fallo criptográfico demostrado.

No se otorga aprobación plena por dos hallazgos **MEDIO** verificados en ejecución aislada: (S-01) la exportación de respaldos de clave sobrescribe un archivo existente sin confirmación, con riesgo de pérdida irreversible de un respaldo; y (S-02) los eventos de generación/importación/exportación de claves son renombrados por la propia regex de redacción y pierden su identidad en el log. Tres hallazgos BAJO adicionales quedan como condiciones documentadas o mejoras no bloqueantes.

**Estado de streaming:** BLOQUEADO Y NO INVOCADO. `src/blackvault/core/streaming.py:10-22` solo contiene barreras que lanzan `StreamingNotApprovedError`; `tests/unit/test_streaming.py:11-18` mantiene los dos SKIP con el motivo «pendiente de aprobación de Seguridad»; `src/blackvault/config/settings.py:19` fija `STREAMING_APPROVED = False`. La búsqueda estática en `src/` no encontró llamadas a `encrypt_stream`/`decrypt_stream` desde CLI ni servicios (solo la importación de módulo en `core/__init__.py:2` y el mensaje de rechazo de `flags=0x01` en `integrity/format.py:77-79`). Coincide con `docs/reviews/SEC-FORMAT-REVIEW.md:29-33`. **`streaming_allowed = false`.**

**Resumen de severidades:** 0 CRÍTICO · 0 ALTO · 2 MEDIO · 3 BAJO = **5 hallazgos**.

---

## 2. Hallazgos

### MEDIO

**S-01 — MEDIO — Exportación/respaldo de clave que sobrescribe sin confirmación (RF-10, RF-05).**
- `[OBSERVADO]` `KeyStore.export(..., overwrite: bool = True)` en `src/blackvault/keys/store.py:137-142` invoca `atomic_write_bytes(..., overwrite=overwrite, ...)`, y `AtomicWriter` respeta ese valor sin pedir confirmación (`src/blackvault/files/safe_write.py:28-29,60-63`).
- `[OBSERVADO]` `KeyService.export_key` (`src/blackvault/services/key_service.py:43-46`) no expone ni fija `overwrite`; el adaptador CLI (`src/blackvault/cli/commands/export_key.py:10-18`) pide la ruta, muestra la advertencia de exposición y llama a `export_key` sin capturar `OverwriteError`, a diferencia de los flujos de cifrado/descifrado (`cli/commands/encrypt.py:19-31`, `cli/commands/decrypt.py:15-27`).
- `[OBSERVADO]` Sonda funcional aislada (salida real, sección 4): `P11 export_overwrote_existing True` — un archivo de respaldo preexistente fue reemplazado silenciosamente.
- Impacto: `[SUPUESTO]` si el destino era el único respaldo de una clave utilizada en archivos cifrados, la sobrescritura equivale a pérdida irreversible del contenido (RF-05). No hay exposición de material de clave a terceros.
- Corrección recomendada (**no aplicada**): invocar `store.export(..., overwrite=False)` desde el servicio y gestionar `OverwriteError` en `export_key.py` con el mismo patrón de confirmación explícita ya usado en cifrado/descifrado; añadir prueba de CLI «respaldo existente + respuesta «n» ⇒ archivo intacto».

**S-02 — MEDIO — Los eventos de clave renombrados para evitar redacción vuelven a ser redactados (CA-04, RNF-02).**
- `[OBSERVADO]` `src/blackvault/services/key_service.py:22,33,45` emite `material_created`, `material_imported` y `material_exported`.
- `[OBSERVADO]` `src/blackvault/logging/secure_logger.py:28-32` mapea en `_EVENT_ALIASES` solo los nombres antiguos (`key_generated`, `key_imported`, `key_exported`) hacia los nuevos, pero `:37-43` aplica `_FORBIDDEN` a cualquier evento no presente como clave del mapa; la regex de `:17-20` incluye `material`. Por tanto `material_created` → `redacted_created` (y análogamente `*_imported`/`*_exported`).
- `[OBSERVADO]` Sonda funcional aislada (salida real, sección 4): `P10 logged_events [..., 'redacted_created', ...]` con `key_id` conservado.
- Impacto: la redacción es *fail-closed* (no hay fuga), pero se pierde la distinción entre generación, importación y exportación en el registro, degradando la trazabilidad de eventos de clave exigida por CA-04 y por el propio diseño del logger (`secure_logger.py:3-5`).
- Corrección recomendada (**no aplicada**): incluir `material_created`/`material_imported`/`material_exported` en la lista de eventos seguros (o aplicar `_FORBIDDEN` solo a valores de campo, nunca al nombre de evento ya normalizado), conservando `key_id` por allowlist.

### BAJO

**S-03 — BAJO — Manipulación estructural de cabecera produce un mensaje distinto del fallo de autenticación (C-08, RNF-13).**
- `[OBSERVADO]` `src/blackvault/integrity/format.py:63-89` lanza `InvalidFormatError` para magic, suite, `nonce_len`, `header_len` y `metadata_len` inválidos, `UnsupportedVersionError` para versión no soportada (`:65-69`) y `StreamingNotApprovedError` para `flags=0x01` (`:76-79`). En cambio, `key_id`/`nonce` manipulados y truncado/longitud convergen en el `AuthenticationError` genérico (`format.py:100-106`, `core/aead.py:30-32`, `services/decryption_service.py:20-22`).
- `[OBSERVADO]` Sonda funcional aislada (sección 4): `key_id`, `nonce` y `plaintext_len` → `AuthenticationError` con mensaje idéntico al de clave incorrecta y truncado; `header_len` y `suite` → `InvalidFormatError`.
- Valoración: la diferencia revela únicamente que un campo público de la cabecera no es válido; no filtra clave, nonce, etiqueta ni causa criptográfica. Además, el rechazo diferenciado de versión y de `flags` está exigido por CA-14 y por la remediación F-09 de `docs/reviews/SEC-FORMAT-REVIEW.md:131`.
- Condición: documentar esta distinción como excepción deliberada y necesaria del parseo, o unificar todos los fallos posteriores al parseo en `AuthenticationError` si se interpreta C-08 como indistinguibilidad absoluta. **No bloqueante.**

**S-04 — BAJO — Renombrado atómico sin `fsync` del directorio contenedor (RNF-06).**
- `[OBSERVADO]` `src/blackvault/files/safe_write.py:53-66` hace `flush()` + `os.fsync()` sobre el temporal y `os.replace()` (`:63`), pero no sincroniza el directorio padre.
- Valoración: la atomicidad de la operación está garantizada; la durabilidad del rename frente a pérdida de energía no lo está. No afecta a la autenticidad del contenido. **No bloqueante.**

**S-05 — BAJO — ACL de solo propietario en Windows no implementada (RF-16, CA-10).**
- `[OBSERVADO]` `src/blackvault/keys/permissions.py:17-20` usa `os.chmod` también en Windows y `:29-31` hace `is_restricted()` devolver `False` en ese sistema; la limitación está declarada en el propio módulo (`:6-9`), en `README.md` §9 y en `DECISIONS.md` (registro H-10/H-16 del ciclo 1).
- Valoración: primera entrega limitada a macOS; `[SUPUESTO]` no bloqueante mientras no se habilite Windows, siempre que la limitación siga documentada al usuario. **Condición documentada.**

---

## 3. Confirmación explícita de los ocho puntos obligatorios

| # | Punto obligatorio | Dictamen | Evidencia (`archivo:línea` / sonda) |
|---|---|---|---|
| 1 | **AES-256-GCM**: clave 32 B, nonce 12 B aleatorio por operación, tag 16 B, AAD = cabecera byte a byte, sin nonce derivado de `key_id` | **CONFIRMADO** | `config/settings.py:9-12` (32/12/16); `core/aead.py:15-35` (valida clave y nonce, delega en `AESGCM`, `InvalidTag`→`AuthenticationError`); `core/nonce.py:7-16` (`os.urandom`, sin `key_id`); `services/encryption_service.py:19-20` (nonce nuevo y `header.raw` como AAD); `integrity/format.py:36,49-56,90-93` (`raw` copia exacta leída); `services/decryption_service.py:22` e `integrity/verifier.py:20` (AAD = `header.raw`). Sonda P1: `header_len 57`, `tag_len 16`; P2: `nonce_unique True`; P3: manipulación de `key_id`/`nonce` rechazada. |
| 2 | **Cabecera**: magic, versión, flags exactos, longitudes validadas, versión no soportada rechazada sin degradación | **CONFIRMADO** | `integrity/format.py:43-56` (construcción canónica de 57 B) y `:59-93` (magic `:63`, versión `:65-69`, suite `:71-72`, flags exactos `:76-79`, `nonce_len` `:84`, `metadata_len`/`header_len` `:86`, longitudes `:88-89`); `split_file` `:96-107` exige longitud exacta del cuerpo. Sonda P4: versión 2 → `UnsupportedVersionError` sin degradar; P5: `0x02/0x80/0xFF` → `InvalidFormatError`, `0x01` → `StreamingNotApprovedError`. |
| 3 | **Claves**: CSPRNG, 0600 desde creación, Base64 estricto, ID preservado en respaldo (H-01 corregido), sin secretos en logs ni mensajes de error | **CONFIRMADO** | `core/nonce.py:11-16` + `keys/key.py:17-25` (`os.urandom`); `files/safe_write.py:30-44` (`mkstemp` + `fchmod` sobre el descriptor **antes** de escribir, `OSError` propagado) con `mode=0o600` en `keys/store.py:59,142`; `restrict_dir` 0700 en `keys/store.py:55`; `keys/codec.py:15-29` (`validate=True` + recodificación canónica); `keys/codec.py:32-36` y `keys/store.py:82-100,115-135` (formato `<id_hex>:<base64>`; Base64 puro exige ID → `KeyIdRequiredError`); `errors/exceptions.py:1-5,55-90` (mensajes estáticos sin material). Sondas P7 (`0o600` archivo, `0o700` directorio), P8 (ID y clave preservados; ID duplicado rechazado; Base64 sin ID rechazado), P9 (Base64 no canónico rechazado). Excepción de plataforma: S-05. |
| 4 | **Errores**: misma respuesta para clave incorrecta, manipulación y truncado; sin filtrado de causa criptográfica | **CONFIRMADO para fallos criptográficos; condición S-03 para campos estructurales** | `integrity/format.py:96-107` (longitud → `AuthenticationError`), `core/aead.py:30-35` (`InvalidTag`/`ValueError` → `AuthenticationError`), `services/decryption_service.py:20-22` (ID de clave → `AuthenticationError`), `errors/exceptions.py:81-90` (`TruncatedFileError` es alias, no error distinguishable). Sonda P3: `AuthenticationError` con texto **idéntico** para manipulación de ciphertext, clave incorrecta y truncado; sonda adicional: `key_id`, `nonce` y `plaintext_len` manipulados dan el mismo mensaje. Los campos estructurales inválidos conservan mensaje propio (S-03), sin filtrar secretos. |
| 5 | **Archivos**: original intacto, temporal + rename atómico, sin sobrescritura sin confirmación, limpieza en fallo | **CONFIRMADO para cifrado/descifrado e importación; condición S-01 para exportación** | `files/paths.py:7-23,21-29` (lectura resuelta; salida ` nombre.enc`/`.dec`, nunca el original); `files/safe_write.py:25-46` (temporal en el mismo directorio, `fsync`, `os.replace`), `:53-66`, `:68-85` (`_cleanup` en `__exit__` si no hay commit); `cli/commands/encrypt.py:15-31` y `decrypt.py:15-27` (confirmación explícita); `keys/store.py:132-134` (importación con ID duplicado rechazada salvo confirmación). Sonda P8: importación duplicada → `OverwriteError`. Excepción verificada: S-01 (exportación). |
| 6 | **Logging**: redacción campo por campo sin exponer claves; revisión de `logs/blackvault.log` real | **CONFIRMADO sin exposición; condición S-02 por trazabilidad** | `logging/secure_logger.py:17-26` (regex de términos prohibidos, valor secreto, allowlist), `:37-50` (redacción por campo, `key_id` permitido), `:76-85` (serialización de campos permitidos). Revisión real del log: 150 líneas; 81 registros JSON con eventos `encrypt_ok`, `decrypt_ok`, `verify_ok`, `file_info`, `operation_rejected` y solo campos allowlisted; 69 líneas históricas anteriores a la corrección, todas literalmente `[REDACTADO: campo sensible omitido]`; **0 coincidencias** de patrones de clave (Base64 de 44 caracteres terminado en `=` o hex de 64) en ninguna línea. No se imprimieron valores de secretos. S-02 degrada los nombres de evento, no la confidencialidad. |
| 7 | **Streaming**: barreras y SKIP intactos; ninguna invocación desde CLI/servicios | **CONFIRMADO** | `core/streaming.py:10-22`; `config/settings.py:19`; `tests/unit/test_streaming.py:8-18`; `cli/commands/settings.py:17-19` y `cli/banner.py:24` (estado «no implementado»). Búsqueda estática en `src/`: ninguna llamada a `encrypt_stream`/`decrypt_stream` fuera del propio módulo; `flags=0x01` se rechaza en `integrity/format.py:76-79`. Sonda P5: `flags=0x01` → `StreamingNotApprovedError`. |
| 8 | **Gobernanza**: sin secretos en config, dependencias fijadas, sin publicación | **CONFIRMADO** | `config/settings.py:1-35` (solo constantes y rutas; sin claves ni contraseñas); `pyproject.toml:6-13` (`cryptography==46.0.7`, `rich==14.2.0`, `PyNaCl==1.6.2`, `pytest==8.4.2` fijados); `README.md` presente con los nueve apartados de CA-10; búsqueda de patrones de secreto en `README.md`, `DECISIONS.md`, `BLOCKERS.md`, `CHANGELOG.md`, `pyproject.toml` y la spec: 0 coincidencias. No existen `.git/` ni `.github/` en el proyecto (sin commits, push ni publicación). |

---

## 4. Declaración de ejecución y evidencia real

**No se ejecutó la batería `pytest`.** Motivo: `tests/conftest.py:34-78` escribe evidencia por caso en `tests/evidence/darwin/` durante `pytest_configure`/`pytest_runtest_logreport`, y `tests/conftest.py:27-31` solo aisla los logs; ejecutar la batería modificaría archivos existentes del repositorio, incompatible con el régimen de solo lectura. Las afirmaciones «49 passed, 2 skipped» de `docs/evidence/F3-TESTS.md:102-116` se citan como documentos leídos, **no** como resultados reproducidos en esta auditoría.

**Sí se ejecutaron dos sondas funcionales aisladas**, con datos sintéticos, `PYTHONPATH=src`, y variables `BLACKVAULT_LOG_DIR`/`BLACKVAULT_KEYSTORE` dirigidas a `tempfile.mkdtemp` bajo `$TMPDIR`. Scripts: `$TMPDIR/sec_audit_probe.py` y `$TMPDIR/sec_aad_probe.py` (fuera del repositorio). Salida literal relevante:

```text
P1 header_len 57 magic b'BLACKVLT' version 1 suite 1 flags 0 nonce_len 12 key_id_ok True plaintext_len 85 body_len 101 tag_len 16
P2 nonce_unique True nonce_len 12
P3 tamper   : AuthenticationError|Clave incorrecta o archivo manipulado; verificación fallida, no se generó salida.
P3 wrongkey : AuthenticationError|Clave incorrecta o archivo manipulado; verificación fallida, no se generó salida.
P3 truncate : AuthenticationError|Clave incorrecta o archivo manipulado; verificación fallida, no se generó salida.
P3 identical True
P4 version  : UnsupportedVersionError|Versión de formato no soportada (2); se requiere la versión 1.
P5 flags 0x02/0x80/0xff: InvalidFormatError|El archivo no tiene un formato .enc válido.
P5 flags 0x01: StreamingNotApprovedError|El modo streaming está bloqueado hasta la aprobación de Seguridad; no está implementado en v1.
P6 empty blob_len 73 recovered_len 0
P7 keyfile_mode 0o600 dir_mode 0o700
P8 backup_id_preserved True key_preserved True
P8 overwrite_same_id_blocked: OverwriteError|...
P8 pure_base64_without_id: KeyIdRequiredError|...
P9 strict_b64_bad_padding / extra_chars: InvalidKeyError|...
P10 logged_events ['encrypt_ok', ..., 'redacted_created', 'encrypt_ok'] key_id_present True
P11 export_overwrote_existing True

AAD: key_id -> AuthenticationError|...
     nonce -> AuthenticationError|...
     plaintext_len -> AuthenticationError|...
     header_len -> InvalidFormatError|...
     suite -> InvalidFormatError|...
```

Tras las sondas, `logs/blackvault.log` del repositorio conservó su fecha de modificación original (10:47:16), confirmando que no se escribió en él.

**[NO VERIFICADO]** Comportamiento en Linux y Windows; rendimiento con archivos de 64 MiB; batería completa de 13 pruebas ejecutada en esta auditoría; dictamen criptográfico de streaming (permanecen abiertos F-01 a F-12 de `docs/reviews/SEC-FORMAT-REVIEW.md`).

---

## 5. Condiciones pendientes

1. **Cerrar S-01** antes de dar por superados CA-05/CA-06/CA-08: la exportación de respaldos debe exigir confirmación explícita cuando el destino exista (misma política que cifrado/descifrado e importación), con evidencia de prueba de respuesta «n».
2. **Cerrar S-02** antes de dar por superado CA-04: corregir la normalización de nombres de evento para que `material_created`/`material_imported`/`material_exported` no sean redactados por la regex de `material`, conservando `key_id` y la redacción de valores sensibles.
3. **Documentar S-03** como excepción deliberada de C-08 (rechazo de formato para campos públicos inválidos vs. `AuthenticationError` para fallo criptográfico), o unificar mensajes si Seguridad exige indistinguibilidad absoluta. No bloqueante, pero debe quedar registrado.
4. **Mantener streaming bloqueado**: `core/streaming.py` sin funcionalidad, SKIP intactos y CA-07/prueba 9 condicionados hasta que C-01 a C-08 de `docs/reviews/SEC-FORMAT-REVIEW.md` estén cerradas y firmadas. Esta auditoría **no habilita** streaming.
5. **S-04/S-05**: registrar como limitaciones aceptadas la ausencia de `fsync` de directorio y la ACL de Windows pendiente, con responsable y fecha, o corregirlas en la entrega multiplataforma.
6. No dar por superados CA-08 ni CA-09 sin una nueva revisión que verifique el cierre de S-01 y S-02 con evidencia real.

---

## 6. Cierre

El código implementado es criptográficamente sólido en el modo de operación única y no contiene secretos en logs, errores, configuración ni documentación. El veredicto es **APROBADO CON CONDICIONES**: las dos condiciones bloqueantes (S-01, S-02) son de manejo seguro de respaldos y trazabilidad de logs, no de primitivas criptográficas. La decisión operativa sobre streaming permanece inalterada: **no aprobado, no implementado, no invocado**.

Este acta es una revisión independiente en modo solo lectura. No aprueba el propio trabajo del autor, no modifica código, no ejecuta la batería de pruebas del repositorio y no sustituye la aprobación del CO ni los dictámenes de QA y Code Reviewer.
