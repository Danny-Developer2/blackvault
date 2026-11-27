# BLACKVAULT — Fase 3, evidencia real de pruebas (F3-TESTS)

- **Fecha:** 2026-11-27 (CST, UTC-06:00)
- **SO:** macOS 15.8.2, kernel Darwin, arquitectura x86_64 (`uname -m` → `x86_64`; `sw_vers -productVersion` → `15.8.2`)
- **Entorno:** entorno virtual existente `/Users/ing_juan/Desktop/BlackVault/.venv`. No se instalaron dependencias nuevas; no se usó red; no se hizo commit, push ni publicación.
- **Alcance:** FASE 3 — implementación y pruebas. Streaming NO implementado ni simulado (decisión 5 / condición C2); sus pruebas específicas quedan en SKIP por «pendiente de aprobación de Seguridad».

## 1. Comando ejecutado (literal)

```bash
cd /Users/ing_juan/Desktop/BlackVault
.venv/bin/python -m pytest
```

## 2. Versiones reales del entorno (salida literal)

```text
###PYTHON###
Python 3.14.9
###LIBS###
cryptography 46.0.7
PyNaCl 1.6.2
pytest 8.4.2
rich 14.2.0
cffi 2.1.1
###OS###
x86_64
15.8.2
```

## 3. Salida real de pytest (literal)

```text
============================= test session starts ==============================
platform darwin -- Python 3.14.9, pytest-8.4.2, pluggy-1.7.0
rootdir: /Users/ing_juan/Desktop/BlackVault
configfile: pyproject.toml
testpaths: tests
collected 36 items

tests/acceptance/test_cli.py ....                                        [ 11%]
tests/integration/test_roundtrip.py ...................                  [ 63%]
tests/unit/test_format.py ...........                                    [ 94%]
tests/unit/test_streaming.py ss                                          [100%]

=========================== short test summary info ============================
SKIPPED [1] tests/unit/test_streaming.py:11: pendiente de aprobación de Seguridad
SKIPPED [1] tests/unit/test_streaming.py:16: pendiente de aprobación de Seguridad
======================== 34 passed, 2 skipped in 1.80s ==========================
```

- **Recolectadas:** 36
- **Pasadas:** 34
- **Fallidas:** 0
- **Skip:** 2 (streaming, motivo exacto «pendiente de aprobación de Seguridad»)
- **Ciclos de corrección:** 1 (un error de sintaxis en una literal `bytes` no-ASCII de `tests/conftest.py`, corregido antes de la segunda ejecución; la salida de arriba corresponde a la ejecución final sobre el código definitivo).

## 4. Cobertura efectiva (pruebas ejecutadas)

| Caso obligatorio / requisito | Prueba(s) | Resultado |
|---|---|---|
| Cifrado correcto (RF-01) | `test_01_encrypt_then_decrypt` | PASS |
| Descifrado correcto (RF-02, RF-11) | `test_01_encrypt_then_decrypt`, `test_10_empty_file_roundtrip` | PASS |
| Hash original vs recuperado (CA-03) | `test_02_and_03_sha256_original_vs_recovered`, `test_11_large_file_within_limit` | PASS |
| Clave incorrecta (CA-05) | `test_05_wrong_key_rejected_without_output`, `test_06_wrong_key_bytes_same_key_id_rejected` | PASS |
| Manipulación de 1 byte (CA-05) | `test_07_one_byte_tamper_detected`, `test_08_header_nonce_tamper_detected`, `test_15_verification_without_delivering_content` | PASS |
| Truncado (CA-05) | `test_09_truncation_detected` | PASS |
| Ruta inexistente (RF-07) | `test_13_nonexistent_path_rejected` | PASS |
| Archivo vacío | `test_10_empty_file_roundtrip` (cabecera 57 B + tag 16 B; verificación ejecutada con cuerpo vacío) | PASS |
| Archivo grande dentro del límite (1 MiB) | `test_11_large_file_within_limit` | PASS |
| Protección ante sobrescritura (RF-10) | `test_14_overwrite_protection`, `test_atomic_writer_commit_and_overwrite_guard` | PASS |
| Interrupción simulada / limpieza de temporales (RNF-05/06) | `test_atomic_writer_cleans_temp_on_exception` | PASS |
| No exposición de claves en logs (RNF-02) | `test_20_no_key_material_in_logs`, `test_key_store_file_has_0600_and_metadata_only` | PASS |
| Verificación de la CLI (CA-01, CA-02) | `test_cli_shows_literal_banner_status_and_menu`, `test_cli_option_09_reports_security_configuration`, `test_cli_option_03_warns_before_exposing_key` | PASS |
| CLI sin cripto (regla dura §2 CTO) | `test_cli_never_imports_crypto_or_core` | PASS |
| Formato canónico 57 B, AAD byte-a-byte, versión, suite, flags | `test_header_is_57_canonical_bytes`, `test_header_aad_uses_exact_bytes_read`, `test_unsupported_version_is_rejected`, `test_streaming_flag_is_rejected`, `test_bad_magic_is_rejected` | PASS |
| Claves: Base64 estricto, 0600, exportar/importar, metadatos | `test_base64_strict_validation`, `test_key_store_file_has_0600_and_metadata_only`, `test_19_key_export_import_roundtrip` | PASS |
| Nonce único por operación (CA-15) | `test_18_unique_nonce_per_operation` | PASS |
| Límite documentado 64 MiB y rechazo con aviso de streaming | `test_12_file_above_limit_rejected` | PASS |
| Argon2id no disponible en v1 (decisión 3) | `test_argon2id_not_available_in_v1`, `test_cli_option_09_reports_security_configuration` | PASS |
| Barrera de streaming (decisión 5) | `test_streaming_barrier_is_not_implemented` | PASS |
| Streaming (pruebas específicas) | `tests/unit/test_streaming.py` (2 pruebas) | SKIP — pendiente de aprobación de Seguridad |

## 5. Notas de integridad de la evidencia

- La salida se obtuvo ejecutando el comando real contra el código final; no se reconstruyó a mano.
- Los datos de prueba son sintéticos; no se usaron secretos reales.
- `logs/blackvault.log` es generado por la aplicación; la prueba `test_20_no_key_material_in_logs` verifica que ni el Base64 de la clave ni su representación hexadecimal aparecen en él.
- Quedan fuera de este acta, por decisión de gobernanza: auditoría independiente de Seguridad, aprobación de QA y Code Reviewer, revisión criptográfica del formato streaming, empaquetado multiplataforma y publicación.

## 6. Ciclo de corrección 1 (Fase 4)

- **Fecha:** 2026-11-27 (CST, UTC-06:00). **SO:** macOS 15.8.2 x86_64.
- **Alcance:** corrección de los hallazgos H-01..H-17 de `docs/reviews/CODE-REVIEW.md` que corresponden a código y configuración. Streaming **NO** implementado ni simulado (barreras y 2 SKIP intactos). README.md ya existía desde la Fase 5 (no se creó en este ciclo) y no se publicó nada.
- **Comando ejecutado (literal):**

```bash
cd /Users/ing_juan/Desktop/BlackVault
.venv/bin/python -m pytest -q
```

- **Salida real (literal, ejecución final):**

```text
.................................................ss                      [100%]
=========================== short test summary info ============================
SKIPPED [1] tests/unit/test_streaming.py:11: pendiente de aprobación de Seguridad
SKIPPED [1] tests/unit/test_streaming.py:16: pendiente de aprobación de Seguridad
49 passed, 2 skipped in 2.75s
```

- **Recuento:** 51 recolectadas · **49 pasadas** · 0 fallidas · 2 SKIP (streaming, motivo «pendiente de aprobación de Seguridad»). Código de salida: 0.
- **Ciclos reales:** 2. Ciclo 1: `2 failed, 47 passed, 2 skipped in 3.79s` (fallos: flag `0xFF` caía en `StreamingNotApprovedError` en vez de `InvalidFormatError`, y el alias `material_created` era redactado por la regex). Ambos corregidos; la salida de arriba corresponde al ciclo 2, sin cambios posteriores al código.
- **Evidencia individual por caso (H-09):** `tests/evidence/darwin/<caso>/` contiene `evidence.json` (caso, comando, stdin, outcome, código de salida, duración), `stdout.txt`, `stderr.txt` y `exit_code.txt` para cada una de las 51 pruebas. `tests/evidence/darwin/environment.json` registra SO (`macOS-15.8.2-x86_64-i386-64bit-Mach-O`), Python 3.14.9 y dependencias reales: cryptography 46.0.7, rich 14.2.0, pytest 8.4.2, PyNaCl 1.6.2. Generado por el hook de `tests/conftest.py` durante la ejecución real; no escrito a mano.
- **Cambios aplicados:** H-01 respaldo `<key_id_hex>:<base64>` y Base64 puro sólo con ID explícito (nuevo `KeyIdRequiredError`), con prueba de cifrar→exportar texto→importar→descifrar con hash idéntico; H-02 `AtomicWriter` aplica modo 0600 al descriptor antes de escribir y propaga `OSError` de chmod; H-03(parte código) dependencias fijadas en `pyproject.toml` (sin instalar nada); H-04 claves con escritura atómica e importación con ID duplicado rechazada salvo confirmación; H-05 `KeyService.with_default_store()` y prueba estática ampliada a `keys/files/integrity/core`; H-06 truncado, manipulación y clave incorrecta unificados en `AuthenticationError` (`UnsupportedVersionError` sólo para versión), con prueba de mensaje idéntico; H-07 `flags` exactamente `0x00` con prueba parametrizada `0x02/0x80/0xFF`; H-08 redacción campo por campo, eventos de clave renombrados y `key_id` conservado; H-09 evidencia por caso; H-10 limitación Windows registrada en `DECISIONS.md`; H-11 `pytest.raises(InvalidFormatError)`; H-12 `ensure_no_overwrite` eliminado; H-13 `BLACKVAULT_LOG_DIR`; H-14 umbral 64 MiB registrado en `DECISIONS.md`; H-15 logs de prueba aislados por `tmp_path`; H-16 pruebas CLI de confirmación de sobrescritura (sí/no) e interrupción sin `.part`; H-17 validación explícita de nonce en `core/aead.py`.
- **No aplicado:** streaming en ninguna forma; el caso OBS-01 (`printf '0\n'`) se deja intacto por decisión de QA; README y publicación quedan fuera de este ciclo.

## 7. Ciclo de corrección 2 (cierre de S-01, S-02 y R-05)

- **Fecha:** 2026-11-27 (CST, UTC-06:00). **SO:** macOS 15.8.2 x86_64. **Entorno:** `.venv` existente (`Python 3.14.9`); no se instalaron dependencias, no se usó red, no se hizo commit/push ni publicación.
- **Alcance:** cierre de los hallazgos MEDIO **S-01** y **S-02** de `docs/reviews/SEC-CODE-REVIEW.md` y de la inconsistencia documental **R-05** de `docs/reviews/CODE-REVIEW-CYCLE1.md`. Streaming **NO** implementado ni invocado (barreras y 2 SKIP intactos). No se modificaron `README.md`, `docs/KEY-BACKUP-RECOVERY.md` ni las actas de revisión.
- **Comando ejecutado (literal):**

```bash
cd /Users/ing_juan/Desktop/BlackVault
.venv/bin/python -m pytest -q
```

- **Salida real (literal):**

```text
.....................................................ss                  [100%]
=========================== short test summary info ============================
SKIPPED [1] tests/unit/test_streaming.py:11: pendiente de aprobación de Seguridad
SKIPPED [1] tests/unit/test_streaming.py:16: pendiente de aprobación de Seguridad
53 passed, 2 skipped in 4.10s
EXIT_CODE=0
```

- **Recuento:** 55 recolectadas · **53 pasadas** · 0 fallidas · 2 SKIP (streaming, motivo exacto «pendiente de aprobación de Seguridad»). Código de salida: 0.
- **Verificación adicional:** ejecución aislada de las 4 pruebas nuevas → `4 passed in 0.83s`, `EXIT_CODE=0`.
- **Cambios aplicados:**
  - **S-01:** `KeyStore.export(..., overwrite=False)` (antes `True`), con la comprobación de existencia y el `os.replace` dentro de `AtomicWriter` (escritura atómica, sin ventana de sobrescritura). `KeyService.export_key(..., overwrite=False)` propaga el valor. `cli/commands/export_key.py` captura `OverwriteError`, pide confirmación explícita y sólo reintenta con `overwrite=True` si el usuario responde afirmativamente; el mismo patrón ya usado por cifrado/descifrado/importación. Sin confirmación, el respaldo preexistente queda intacto.
  - **S-02:** `logging/secure_logger.py` incorpora `_SAFE_EVENTS`, allowlist de los eventos emitidos por la aplicación (`material_created`, `material_imported`, `material_exported`, `encrypt_ok`, `decrypt_ok`, `verify_ok`, `file_info`, `operation_rejected`, `internal_error`). `_safe_event` normaliza los alias heredados y devuelve el nombre de la allowlist sin aplicar la regex; los eventos desconocidos siguen redactándose en modo fail-closed. La redacción campo por campo y el `key_id` (CA-04) no se alteran: ahora `material_created`/`material_imported`/`material_exported` aparecen con su nombre real en el log.
  - **R-05:** el enunciado del §6 se corrige a «README.md ya existía desde la Fase 5 (no se creó en este ciclo)», acorde con el entregable real.
- **Pruebas añadidas:** `test_key_store_export_requires_explicit_overwrite` (fallo cerrado y sobrescritura intencional con otra clave); `test_log_events_keep_real_names_field_redaction_and_fail_closed` (nombres reales en log aislado `tmp_path`, `key_id` conservado, valor Base64 redactado, evento desconocido fail-closed); `test_cli_export_confirmation_declined_preserves_existing_backup` (S-01-a: respuesta «n» conserva el respaldo); `test_cli_export_confirmation_accepted_replaces_existing_backup` (S-01-b: respuesta «s» lo reemplaza).
- **Estado:** S-01 y S-02 cerrados con evidencia ejecutada; R-05 corregido en este acta. S-03/S-04/S-05 (BAJO, no bloqueantes) y la decisión de streaming quedan fuera de este ciclo; streaming sigue **bloqueado**.
