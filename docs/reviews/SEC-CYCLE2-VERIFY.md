# BLACKVAULT — Verificación independiente del ciclo 2 (S-01, S-02)

- **Archivo:** `docs/reviews/SEC-CYCLE2-VERIFY.md`
- **Fecha:** 2026-11-27 (CST, UTC-06:00). **Revisor:** Cybersecurity Engineer — Departamento de Ingeniería (Hermes); no autor del código.
- **Régimen:** SOLO LECTURA. No se modificaron código, tests ni actas existentes; único archivo escrito en el repositorio: el presente acta. Las sondas y la copia de ejecución vivieron en `$TMPDIR` (`bv-c2-WyFsJG`). Sin instalaciones, red, commit ni publicación.
- **Leído:** `docs/reviews/SEC-CODE-REVIEW.md` (S-01, S-02, condiciones §5), `docs/evidence/F3-TESTS.md` §7, `keys/store.py`, `services/key_service.py`, `cli/commands/export_key.py`, `logging/secure_logger.py`, más `files/safe_write.py`, `cli/prompts.py`, `config/settings.py`, `core/streaming.py`, `tests/unit/test_streaming.py`, `tests/conftest.py` y las pruebas nuevas.

## 1. Veredicto

| Hallazgo | Veredicto | Base |
|---|---|---|
| **S-01** (sobrescritura sin confirmación) | **CERRADO** | Sondas aisladas de `KeyStore.export`, de CLI (respuestas `n`/`s`) y sin temporales residuales. |
| **S-02** (nombres de evento redactados) | **CERRADO** | Los tres eventos aparecen con su nombre real y `key_id`; valor sensible redactado; desconocido fail-closed. |
| Streaming | **SIGUE BLOQUEADO** | 2 SKIP con motivo exacto, barreras que lanzan `StreamingNotApprovedError`, 0 call-sites fuera de la barrera. |

No se afirmó cierre sin ejecución: todas las afirmaciones de abajo provienen de sondas propias o de `pytest` ejecutado, no de documentos leídos.

## 2. Evidencia de sondas (salida recortada, sin secretos)

Scripts: `$TMPDIR/bv-c2-WyFsJG/probe_core.py` y `probe_cli.py`, con `PYTHONPATH=src`, `BLACKVAULT_LOG_DIR` y `BLACKVAULT_KEYSTORE` apuntando a subdirectorios temporales. Comando: `.venv/bin/python <probe> <workdir>`. Datos sintéticos (`KeyMaterial.generate()`); nunca se imprimieron Base64 ni hex de clave.

```text
=== S-01 (store) ===
S01 no_confirm_result OverwriteError | El archivo de destino ya existe; se requiere autorización explícita para sobrescribirlo.
S01 backup_preserved True
S01 residual_temps []
S01 explicit_overwrite_changed_file True
S01 new_key_id_present True
S01 residual_temps_after []

=== S-01 (CLI real, stdin "03\n05\n<dest>\nn|s\n00\n") ===
CLI_S01_declined rc 0 | cancellation_message True | no_success_message True
CLI_S01_declined backup_byte_identical True | residual_temps []
CLI_S01_accepted rc 0 | success_message True | backup_replaced True
CLI_S01_accepted valid_backup_json True | residual_temps []

=== S-02 (eventos emitidos por KeyService.generate/export/import) ===
S02 event_names ['material_created', 'material_exported', 'material_imported', 'encrypt_ok', 'redacted_probe_unknown']
S02 core_events_present True | key_id_in_all_records True | key_id_value_ok True
S02 secret_value_absent True | field_redacted True | unknown_fail_closed True
S02 no_legacy_redaction True

=== Streaming ===
STREAM approved_flag False
STREAM encrypt_stream StreamingNotApprovedError | El modo streaming está bloqueado...
STREAM decrypt_stream StreamingNotApprovedError | El modo streaming está bloqueado...
STREAM skip_markers 2 | skip_decorators 2 | reason_constant True
STREAM call_sites_outside_barrier []
```

Nota de honestidad: la primera revisión estática contó mal el literal del motivo SKIP (está definido una vez como `STREAMING_REASON` y referenciado por dos decoradores); se corrigió la sonda, no el código. El resultado correcto es 2 decoradores SKIP.

## 3. Resultado `pytest` (ejecución real)

`tests/conftest.py:34-78` escribe evidencia por caso dentro de `tests/evidence/darwin/`; ejecutar la batería en el árbol original violaría el régimen de solo lectura. Por ello se ejecutó el intérprete del proyecto contra una **copia byte-idéntica** bajo `$TMPDIR` (`.venv` y `tests/evidence` excluidos; manifiesto SHA-256 de todo `src/**/*.py` y `tests/**/*.py` idéntico: `COPY_SOURCE_IDENTICAL=True`):

```bash
cd "$TMPDIR/bv-c2-WyFsJG/repo-copy"
/Users/ing_juan/Desktop/BlackVault/.venv/bin/python -m pytest -q
```

```text
.....................................................ss                  [100%]
SKIPPED [1] tests/unit/test_streaming.py:11: pendiente de aprobación de Seguridad
SKIPPED [1] tests/unit/test_streaming.py:16: pendiente de aprobación de Seguridad
53 passed, 2 skipped in 3.44s
EXIT_CODE=0
```

Coincide con `docs/evidence/F3-TESTS.md` §7 (53/2). `shasum -a 256 -c` sobre 11 archivos sensibles del repositorio original devolvió `OK` en todos tras las sondas, incluidos `SEC-CODE-REVIEW.md`, `F3-TESTS.md`, `logs/blackvault.log` y `tests/evidence/darwin/environment.json`.

## 4. Declaración final

**No quedan hallazgos de seguridad abiertos que bloqueen la entrega.** S-01 y S-02 están cerrados con evidencia ejecutada; la regresión funcional es limpia y streaming permanece bloqueado y no invocado.

Quedan fuera de este ciclo, y **no bloquean** por su severidad y tratamiento previo documentado: S-03/S-04/S-05 (BAJO, `SEC-CODE-REVIEW.md` §2) y la decisión de gobernanza que condiciona cualquier habilitación de streaming a C-01..C-08 de `SEC-FORMAT-REVIEW.md`. Esta verificación **no habilita** streaming ni sustituye aprobaciones de QA, Code Reviewer o CO.
