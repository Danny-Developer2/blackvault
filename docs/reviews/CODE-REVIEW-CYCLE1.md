# BLACKVAULT — Re-revisión independiente de código tras el ciclo 1 (Code Reviewer)

**Documento:** `docs/reviews/CODE-REVIEW-CYCLE1.md`
**Revisor:** Independent Code Reviewer — Departamento de Ingeniería (Hermes). No es el autor del código ni de la corrección.
**Fecha:** 2026-11-27 (CST, UTC-06:00)
**Régimen:** SOLO LECTURA. No se modificaron fuentes, tests, documentos existentes ni configuración. Único archivo creado: el presente acta. Se ejecutó `.venv/bin/python -m pytest -q` porque el propio encargo lo autoriza como lectura funcional; ese comando, por diseño del hook `tests/conftest.py:34-78`, reescribe los archivos de evidencia por caso en `tests/evidence/darwin/`. No se instalaron dependencias, no se hizo commit/push ni se publicó nada.

**Material leído:** `docs/reviews/CODE-REVIEW.md` (H-01..H-17), `docs/evidence/F3-TESTS.md` §6, `pyproject.toml`, `README.md`, `DECISIONS.md`, `docs/KEY-BACKUP-RECOVERY.md`, `docs/SECURITY-LIMITATIONS.md`, la totalidad de `src/blackvault/` y de los 4 archivos de prueba + `tests/conftest.py`, más verificación estática propia (`grep`/AST) y ejecución real de pytest.

**Convenciones:** `[OBSERVADO]` = cita literal de código/documento o resultado de comprobación ejecutada aquí. `[NO VERIFICADO]` = afirmación que no puede sostenerse con la evidencia disponible (p. ej., comportamiento en Linux/Windows o rendimiento a 64 MiB).

---

## 1. Veredicto

**APROBADO CON CONDICIONES.**

Los 17 hallazgos H-01..H-17 del acta original (`docs/reviews/CODE-REVIEW.md` §2) presentan corrección verificable en código, tests o documentación: 17 CORREGIDO, 0 PARCIAL, 0 ABIERTO. En particular los tres de severidad ALTA que motivaron el RECHAZADO (H-01, H-02, H-03) están cerrados con cita y con prueba ejecutada por este revisor. Se eleva el veredicto de **RECHAZADO** a **APROBADO CON CONDICIONES**, no a APROBADO pleno, por cinco inconsistencias documentales residuales (R-01..R-05) que contradicen el estado corregido en el propio README y en la guía de respaldo, y por la limitación Windows aceptada (H-10) que sigue vigente para la entrega multiplataforma.

**Estado de streaming: bloqueado e intacto.** `src/blackvault/core/streaming.py:10-22` solo contiene barreras que lanzan `StreamingNotApprovedError`; `STREAMING_APPROVED = False` (`src/blackvault/config/settings.py:19`); los 2 SKIP conservan el motivo exacto «pendiente de aprobación de Seguridad» (`tests/unit/test_streaming.py:8-17`) y así aparecen en la ejecución real de este revisor. El umbral de 64 MiB se rechaza con aviso explícito (`settings.py:15-17`, `errors/exceptions.py:27-31`). **Este acta no habilita CA-07, no cierra C-01..C-08 de `docs/reviews/SEC-FORMAT-REVIEW.md` y no da por superadas CA-08/CA-09 por sí sola.**

---

## 2. Ejecución real de pytest (realizada por este revisor)

Comando literal ejecutado en `/Users/ing_juan/Desktop/BlackVault`:

```bash
.venv/bin/python -m pytest -q
```

Salida real (literal):

```text
.................................................ss                      [100%]
=========================== short test summary info ============================
SKIPPED [1] tests/unit/test_streaming.py:11: pendiente de aprobación de Seguridad
SKIPPED [1] tests/unit/test_streaming.py:16: pendiente de aprobación de Seguridad
49 passed, 2 skipped in 3.30s
EXIT_CODE=0
```

- **51 recolectadas · 49 pasadas · 0 fallidas · 2 SKIP · código de salida 0.**
- Coincide con lo documentado en `docs/evidence/F3-TESTS.md:105-112` (la diferencia de tiempo, 3.30 s frente a 2.75 s, es solo duración de la ejecución).
- `tests/evidence/darwin/` contiene 51 directorios de caso, cada uno con `evidence.json`, `stdout.txt`, `stderr.txt` y `exit_code.txt`, más `environment.json` (`SO macOS-15.8.2`, Python 3.14.9, cryptography 46.0.7, rich 14.2.0, pytest 8.4.2, PyNaCl 1.6.2`). `[OBSERVADO]`

---

## 3. Estado de H-01 a H-17

| ID | Severidad original | Estado | Evidencia citada (`archivo:línea`) |
|---|---|---|---|
| **H-01** | ALTO | **CORREGIDO** | `keys/store.py:81-100` (`_parse_backup_text`: `id:base64` y `KeyIdRequiredError` si no hay ID); `keys/codec.py:32-36` (`format_backup` incluye el ID); `services/key_service.py:36-41` (`export_string`); `cli/commands/generate_key.py:13-15` muestra el respaldo con ID; `cli/commands/import_key.py:11-21` pide el ID original; `errors/exceptions.py:59-64`. Prueba real de ida y vuelta con hash idéntico: `tests/integration/test_roundtrip.py:210-222` (test_21) y rechazo de Base64 puro sin ID en `:225-231` (test_22). Ambas pasaron en la ejecución de esta revisión. |
| **H-02** | ALTO | **CORREGIDO** | `files/safe_write.py:30-44`: `tempfile.mkstemp` + `os.fchmod(fd, mode)` **antes** de escribir; `except OSError` cierra el descriptor, borra el temporal y **re-lanza**; `store.py:51-59` y `:137-143` usan `atomic_write_bytes(..., mode=0o600)`; `keys/permissions.py:15-20` ya no suprime `OSError`. Prueba: `tests/unit/test_format.py:94-102` (`test_chmod_failure_is_propagated_and_temp_removed`) y `:85-91` (archivo 0600). |
| **H-03** | ALTO | **CORREGIDO** | `README.md:9-147` contiene los 9 apartados exigidos por CA-10 (`docs/spec/BLACKVAULT-SPEC.md:322`): requisitos `:9`, venv/instalación `:26`, comando `:49`, diez opciones `:58`, flujo de claves `:73`, advertencias `:102`, formato `.enc` `:108`, pruebas/evidencia `:131`, limitaciones `:147`. `pyproject.toml:6-13` fija `cryptography==46.0.7`, `rich==14.2.0`, `PyNaCl==1.6.2` y `pytest==8.4.2` en `dev`. **Salvedad documental:** ver R-01 y R-05. |
| **H-04** | MEDIO | **CORREGIDO** | `store.py:51-60` usa escritura atómica para `save`; `:132-134` rechaza ID duplicado con `OverwriteError`; `cli/commands/import_key.py:22-26` pide confirmación. Pruebas: `tests/unit/test_format.py:141-151` y `tests/integration/test_roundtrip.py:234-242` (test_23). |
| **H-05** | MEDIO | **CORREGIDO** | `cli/menu.py:10,54` delega la construcción en `KeyService.with_default_store()` (`services/key_service.py:14-17`). Prueba estática ampliada a `keys/files/integrity/core`: `tests/acceptance/test_cli.py:78-104`. Comprobación propia adicional: `grep` sobre `src/blackvault/cli/**/*.py` → **sin coincidencias** de imports de esas capas. |
| **H-06** | MEDIO | **CORREGIDO** | `integrity/format.py:59-61` y `:100-106` lanzan `AuthenticationError` para cabecera corta, truncado y longitud manipulada; `errors/exceptions.py:81-90` mantiene `TruncatedFileError` como alias, no como error distinguible; `UnsupportedVersionError` queda solo para versión no soportada (`format.py:65-69`). Prueba de mensaje idéntico: `tests/integration/test_roundtrip.py:245-263` (test_24). Nota: `flags=0x01` conserva mensaje propio de barrera de streaming (`format.py:77-78`), decisión deliberada ajena a H-06. |
| **H-07** | MEDIO | **CORREGIDO** | `integrity/format.py:20-21` define `FLAGS_SINGLE = 0x00`; `:73-79` rechaza **cualquier** valor distinto de `0x00` (0x01 → barrera de streaming; resto → `InvalidFormatError`). Prueba parametrizada `0x02/0x80/0xFF`: `tests/unit/test_format.py:52-66`. |
| **H-08** | MEDIO | **CORREGIDO** | `logging/secure_logger.py:17-26` (allowlist de campos), `:28-32` (alias de eventos de clave), `:37-50` (redacción **campo por campo**, nunca del mensaje completo), `:76-85` (`log_event` serializa solo campos permitidos). `services/key_service.py:22,33,45` emite `material_created/imported/exported` conservando `key_id`. Prueba: `tests/unit/test_format.py:113-125` verifica que `material_created` y el `key_id` sobreviven y que ya no aparece `[REDACTADO: campo sensible omitido]`. |
| **H-09** | MEDIO | **CORREGIDO** | `tests/conftest.py:34-78` genera evidencia por caso (comando, stdin, outcome, código de salida, duración, referencia al entorno) y `stdout.txt`/`stderr.txt`/`exit_code.txt`; `tests/evidence/darwin/` verificado: 51/51 casos con los 4 artefactos. Documentado en `docs/evidence/F3-TESTS.md:114`. Salvedad menor: ver R-06. |
| **H-10** | MEDIO | **CORREGIDO (como limitación documentada)** | No se implementó ACL de Windows; se aceptó documentalmente: `DECISIONS.md:37`, `README.md:152`, `docs/SECURITY-LIMITATIONS.md:13`, `keys/permissions.py:6-9,17-19,29-31` (`is_restricted` devuelve `False` en Windows). Coherente con la entrega macOS de `DECISIONS.md:23`. Sigue siendo un bloqueo para la entrega multiplataforma (condición). |
| **H-11** | BAJO | **CORREGIDO** | `tests/unit/test_format.py:69-72` usa `pytest.raises(InvalidFormatError)` en lugar de `Exception`. |
| **H-12** | BAJO | **CORREGIDO** | `files/paths.py:1-29` ya no contiene `ensure_no_overwrite`; búsqueda estática propia en `src/` y `tests/`: **sin coincidencias**. La comprobación vive en `safe_write.py:28-29,60-62`. |
| **H-13** | BAJO | **CORREGIDO** | `config/settings.py:29-35` admite `BLACKVAULT_LOG_DIR` antes de caer en `<proyecto>/logs`; `tests/conftest.py:27-31` lo usa como fixture autouse. |
| **H-14** | BAJO | **CORREGIDO** | `DECISIONS.md:29` y `:36` registran el umbral de 64 MiB y su justificación operativa; `config/settings.py:15-17`. |
| **H-15** | BAJO | **CORREGIDO** | `tests/conftest.py:27-31` aisla los logs por `tmp_path`; `tests/integration/test_roundtrip.py:202` lee de `os.environ["BLACKVAULT_LOG_DIR"]`. La batería ejecutada aquí no escribió en `logs/blackvault.log` del repositorio. |
| **H-16** | BAJO | **CORREGIDO** | `tests/acceptance/test_cli.py:55-75` cubre confirmación de sobrescritura rechazada y aceptada; `tests/integration/test_roundtrip.py:266-280` (test_25) interrumpe el commit y verifica ausencia de destino y de `.part`. |
| **H-17** | BAJO | **CORREGIDO** | `core/aead.py:9-12` valida tipo y `len(nonce) == settings.NONCE_LEN` y lanza `InvalidFormatError`; aplicado en `encrypt` `:19` y `decrypt` `:27`. Prueba parametrizada: `tests/unit/test_format.py:105-110`. |

**Resumen:** 17 CORREGIDO · 0 PARCIAL · 0 ABIERTO. Ningún hallazgo original sigue abierto.

---

## 4. Hallazgos residuales (nuevos, no bloqueantes para elevar a APROBADO CON CONDICIONES)

| ID | Severidad | Descripción y evidencia |
|---|---|---|
| **R-01** | MEDIO (documental) | `README.md:47` afirma que `pyproject.toml` «no contiene una sección `dependencies` con versiones fijadas» y que `pip install .` no instala las dependencias. **[OBSERVADO]** `pyproject.toml:6-13` sí las declara fijadas, y el propio `README.md:154` lo confirma. El README se contradice internamente en un contenido exigido por CA-10 (apartado 2). Un lector de entorno limpio que siga §2 instalará igualmente porque el comando explícito de `:35-37` es correcto, pero la guía contiene información falsa sobre el entregable. |
| **R-02** | BAJO (documental) | `README.md:96` y `docs/KEY-BACKUP-RECOVERY.md:58` dicen que «el desarrollador está corrigiendo H-01 en paralelo» y aconsejan esperar a la verificación. **[OBSERVADO]** H-01 está corregido (`keys/store.py:81-100`, test_21), y `README.md:153` y `docs/SECURITY-LIMITATIONS.md:14` ya lo dan por cerrado. Texto obsoleto que puede hacer desconfiar al usuario de un respaldo `id:base64` válido. |
| **R-03** | BAJO (documental) | `docs/KEY-BACKUP-RECOVERY.md:94` lista como mensaje de fallo «El archivo cifrado está truncado o incompleto; no se generó salida.», que ya no existe: `errors/exceptions.py:81-84` unificó truncado, manipulación y clave incorrecta en `AuthenticationError` (H-06). Guía de recuperación desactualizada. |
| **R-04** | BAJO (documental) | `docs/KEY-BACKUP-RECOVERY.md:104` advierte que importar un ID duplicado «puede reemplazar el archivo sin confirmación (H-04)». **[OBSERVADO]** `keys/store.py:132-133` lanza `OverwriteError` y `cli/commands/import_key.py:22-26` pide confirmación; test_23 lo verifica. Advertencia ya innecesaria y contradictoria. |
| **R-05** | BAJO (documental) | `docs/evidence/F3-TESTS.md:94` afirma del ciclo 1 «No se creó README». **[OBSERVADO]** `README.md` existe con 170 líneas y los 9 apartados de CA-10. El acta de evidencia quedó desactualizada respecto del entregable final. |
| **R-06** | INFORMATIVO | La evidencia por caso (`tests/conftest.py:64-78`) usa el comando **de la suite** (`.venv/bin/python -m pytest -q`) como `command` y deja `stdin`/`stdout`/`stderr` vacíos en los casos que pasan; `outcome` y `exit_code` sí son individuales. Cubre lo exigible, pero no es un registro de comando por caso CLI. `[NO VERIFICADO]` que se espere un nivel superior de granularidad. |

**Nota sobre H-07:** `flags = 0x01` produce `StreamingNotApprovedError` (`format.py:77-78`) en lugar de `InvalidFormatError`. Es la barrera de streaming deliberada, no un valor de flags aceptado; no reabre H-07.

---

## 5. Recomendación al PM

1. **Aceptar el veredicto APROBADO CON CONDICIONES** y dar por cerrados H-01..H-17. No presentar el acta original `CODE-REVIEW.md` como aprobada: mantener ambos documentos y su cronología.
2. **Corrección documental de una sola pasada** (sin tocar código): R-01 y R-05 en `README.md:47` / `docs/evidence/F3-TESTS.md:94`; R-02..R-04 en `docs/KEY-BACKUP-RECOVERY.md:58,94,104`. Responsable sugerido: Technical Writer; verificación posterior por Project Control. No bloquea la fase, pero debe quedar registrada antes de cerrar CA-10 como «documentación completa».
3. **Mantener streaming bloqueado** hasta resolver C-01..C-08 / F-01..F-12 de `docs/reviews/SEC-FORMAT-REVIEW.md`. Este acta **no** habilita CA-07 ni la prueba 9.
4. **No dar por superados CA-08 ni CA-09** únicamente con este acta: CA-09 exige los tres documentos de aprobación (QA, Seguridad y Code Reviewer) con revisor, fecha, alcance y dictamen; CA-10 exige ejecución desde entorno limpio siguiendo **solo** el README, que con R-01 debe corregirse primero.
5. **Registrar la limitación Windows (H-10)** como bloqueo explícito para la entrega multiplataforma: requiere ACL de solo propietario antes de soportar Windows.
6. Si el PM decide que R-01..R-05 deben estar cerrados para otorgar APROBADO pleno, solicitar una re-revisión documental breve; no hace falta re-ejecutar la batería si no cambia código.

---

## 6. Cierre

Acta de revisión independiente en modo solo lectura, emitida sobre el estado del repositorio al 2026-11-27. No aprueba trabajo propio, no modifica código, no sustituye la aprobación del CO ni los dictámenes de QA y Seguridad. `[NO VERIFICADO]`: comportamiento en Linux/Windows, rendimiento con archivos de 64 MiB y ejecución desde un entorno limpio distinto del venv existente.
