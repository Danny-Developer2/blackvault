# BLACKVAULT v1.1 — Re-verificación QA tras el ciclo 1 de corrección

- **Documento:** `docs/reviews/V11-QA-REVERIFY.md`
- **Rol:** QA Engineer — Departamento de Ingeniería (Hermes). Auditoría independiente de **solo lectura** sobre el código.
- **Fecha:** 2026-11-27 (CST, UTC-06:00).
- **Régimen:** NO se corrigió código, NO se instalaron dependencias, NO se modificaron tests, spec, decisiones ni actas previas. Único archivo escrito en el repositorio: **el presente acta**. Las sondas y sus salidas residen fuera del repositorio, en `<HOME>/.hermes/cache/scratch/blackvault-qa-reverify/`.
- **Datos:** 100 % sintéticos. **No** se leyó, cifró ni modificó `<HOME>/Downloads/Photos/Photos-1-001`.
- **Barrera:** `settings.STREAMING_APPROVED = False` en el producto (verificado en `settings.py:22`). La conmutación a `True` se hizo **solo en memoria** de los procesos de sonda/subprocesos; el valor en disco no se tocó. Las cuatro invocaciones a `require_approval()` en `core/streaming.py` (`:161`, `:183`, `:256`, `:274`) siguen intactas, verificadas por `grep`.
- **Documentos leídos sin modificar:** `docs/reviews/V11-QA-REPORT.md` (QA-01..QA-04), `docs/evidence/V11-F3-TESTS.md` (§7 «Ciclo de correccion 1»), `docs/reviews/V11-CODE-REVIEW.md` (H-1..H-7), más el código fuente implicado.

## 1. Entorno verificado (salida real)

```console
$ cd <HOME>/Desktop/BlackVault
$ .venv/bin/python --version
Python 3.14.9
$ PYTHONPATH=src .venv/bin/python -c "import cryptography,pytest;print(cryptography.__version__,pytest.__version__)"
cryptography 46.0.7 pytest 8.4.2
$ uname -m ; sw_vers -productVersion
x86_64
15.8.2
$ grep -n 'STREAMING_APPROVED' src/blackvault/config/settings.py
22:STREAMING_APPROVED = False
$ grep -n 'VERSION' src/blackvault/config/settings.py
6:VERSION = "1.1.0"  # QA-03: versión de la aplicación ...
25:FORMAT_VERSION_V2 = 2
```

## 2. Tabla de casos (caso · comando · salida real · resultado)

Todas las salidas son extractos literales de los archivos de `scratch/blackvault-qa-reverify/` (`pytest.txt`, `probe_core.txt`, `memory_16_64.txt`, `large_probe.txt`, `v10_regression.txt`).

| ID | Caso (origen) | Comando / entrada real | Salida real recortada | Resultado |
|---|---|---|---|---|
| R-01 | Batería completa (esperado 113/2) | `.venv/bin/python -m pytest -q` | `..................................................................ss.... [ 62%]` / `........................................... [100%]` · `SKIPPED [1] tests/unit/test_streaming.py:11` y `:16` · `113 passed, 2 skipped in 7.57s` · `PYTEST_EXIT=0` | **PASS** |
| R-02 | H-1: [06]/VerificationService sobre ciphertext manipulado | sonda `probe_core.py`: `byte[78+12+3] ^= 0x01` → `VerificationService().verify_file(p, key)` | `RECHAZADO` · `AuthenticationError` · `Clave incorrecta o archivo manipulado; verificación fallida, no se generó salida.` · `is_auth=true, is_unsupported_format=false` (antes: `valid=True`) | **PASS** |
| R-03 | H-1: [06]/VerificationService sobre commit manipulado | `container[-1] ^= 0x01` → mismo servicio | `RECHAZADO` · `AuthenticationError` · mensaje idéntico al de R-02 · `is_unsupported_format=false` | **PASS** |
| R-04 | H-1 (control): contenedor íntegro | `VerificationService().verify_file(valid.bvault, key)` | `valid_unmodified: true`; `container_size=66171`, `header_len=78`, `chunk_count=17` | **PASS** |
| R-05 | H-3: contador del nonce manipulado → mensaje uniforme | `byte[34] ^= 0x01` (offset 30 de nonce + 4 de prefijo) → [06] | `RECHAZADO` · `AuthenticationError` · `Clave incorrecta o archivo manipulado; verificación fallida, no se generó salida.` · `is_unsupported_format=false` · igual a `AuthenticationError().message` | **PASS** |
| R-06 | H-4: barrera `False` → sin lectura ni hashing de fuentes | sonda con `walk_folder`, `iter_source_chunks`, `hashlib.sha256`, `_iter_container_size` y `_check_free_space` instrumentados | `encrypt` y `decrypt`: `StreamingNotApprovedError` · `barrier_touched: []` · `barrier_output_exists: false` | **PASS** |
| R-07 | H-5: espacio, `disk_usage` lanza `OSError` → fallo cerrado | `fs.shutil.disk_usage` parcheado para lanzar `OSError("simulated ENOSPC probe")`, barrera `True` solo en memoria | `FALLO CERRADO` · `UnsupportedFormatError` · `Formato o cota no soportada; no se realizó ninguna operación.` · `dest_exists: false` | **PASS** |
| R-08 | QA-03 / QA-04: versión y mensaje de `StreamingNotApprovedError` | import directo desde `src` | `version: "1.1.0"` · `format_version_v2: 2` · `streaming_error_message: "El modo streaming de v1.1 está pendiente de la aprobación de Seguridad; permanece bloqueado en el producto."` · `grep` confirma que ya no aparece «no está implementado en v1» | **PASS** |
| R-09 | H-7: estado del contador con escritura atómica | sonda con `os.open`/`os.replace` instrumentados; dos reservas reales (`reserve(3)`, `reserve(2)`) | `starts: [0, 3]`, `peek: 5`, `state_content: "5"` · `trace`: dos pares `replace(.ctr-state-*.tmp → ctr-…state)` · **cero** eventos `O_TRUNC_STATE` · solo `.lock` y `.state` en el directorio | **PASS** |
| R-10 | H-2 / QA-01: RSS 16 MiB vs 64 MiB con `chunk_size=1 MiB` | `.venv/bin/python -m pytest -q -s tests/unit/test_v11_streaming_memory.py` | `[MEDICIÓN RSS REAL] 16 MiB: 37.1 MiB \| 64 MiB: 37.2 MiB \| delta: 0.1 MiB (volumen x4, chunk_size=1 MiB)` · `1 passed in 1.54s` · `MEM_EXIT=0` | **PASS** |
| R-11 | H-2 / QA-01 / CA-V11-07: 1,3 GiB sintético, ida/vuelta y hashes | `large_probe.py`, subproceso limpio, `SIZE_MB=1332`, `chunk_size=1 MiB`, `.bvault` completo | `size_bytes=1396703232` (1,3008 GiB) · `container_bytes=1396740715` · `hash_original=87d7449f…a00c` = `hash_recovered=87d7449f…a00c` (`hashes_identical: true`) · `peak_rss_bytes=47722496` (**45,5 MiB**) · `within_threshold: true` (umbral 68 MiB) · `encrypt=9.76s`, `decrypt=19.03s` · `LARGE_EXIT=0` | **PASS** |
| R-12 | Sin regresiones v1.0 | `.venv/bin/python -m pytest -q tests/acceptance/test_cli.py tests/integration/test_roundtrip.py tests/unit/test_format.py tests/unit/test_streaming.py` | `53 passed, 2 skipped in 4.09s` · los 2 SKIP conservan «pendiente de aprobación de Seguridad» · `V10_EXIT=0` | **PASS** |
| R-13 | Sin secretos en logs | sonda con clave sembrada `0x11*32`, `key_id=031425…f102`; escaneo de `BLACKVAULT_LOG_DIR` en hex y Base64 | `secret_hits: {key_hex: false, key_base64: false, nonce_prefix_hex: false, commit_tag_hex: false}` · único archivo `blackvault.log` con eventos `encrypt_ok`/`verify_ok` | **PASS** |

**Resumen de la tabla:** 13/13 PASS · 0 FAIL · 0 BLOQUEADOS.

## 3. Conclusión explícita sobre QA-01

**QA-01 QUEDA RESUELTO.** El hallazgo original («memoria no acotada durante streaming de archivo grande», 5375 MiB medidos frente al umbral de 68 MiB de CA-V11-07) se ha verificado de nuevo con comandos reales y **ya no se reproduce**:

- R-10: con 16 MiB y 64 MiB de volumen y `chunk_size=1 MiB`, el RSS pico es 37,1 / 37,2 MiB (delta 0,1 MiB al cuadruplicar el volumen): crecimiento constante, no lineal.
- R-11: con **1,3 GiB sintéticos** y contenedor `.bvault` completo, el RSS pico es **45,5 MiB**, por debajo del umbral escrito `4 × 1 MiB + 64 MiB = 68 MiB`; la ida/vuelta conserva el SHA-256 del archivo original (`87d7449f…a00c`, idéntico al recuperado).

La causa observable del hallazgo (materialización del volumen en `contents`, `records` y `plaintexts`) ha desaparecido del código verificado: `core/streaming.py` usa `_encrypt_into` con iterador y sumidero (`:94-147`), `StreamBodyReader` registro a registro (`format.py:275+`) y las variantes `*_to_file` hacen E/S por chunk con promoción solo tras verificar todo (`:173-192`, `:268-285`). **CA-V11-07 cumple en la medición real disponible y C-03 deja de estar bloqueada por QA-01.**

## 4. Conclusión sobre C-01, C-03, C-04 y C-08

QA emite **dictamen de evidencia**; la ratificación formal sigue siendo competencia de Seguridad y la puerta F1-05 del CO.

| Condición | Estado por evidencia de esta re-verificación | Fundamento real |
|---|---|---|
| **C-01** | **CERRADA POR EVIDENCIA** | R-09: la escritura del contador usa temporal en el mismo directorio + `fsync` + `os.replace` + `fsync` de directorio, con traza real de dos `replace` y **ningún** `O_TRUNC` sobre el `.state`; reservas encadenadas `0 → 3`, `peek=5`. Sin regresión del contador global (R-01, R-12) ni del presupuesto (batería de 113 pruebas). |
| **C-03** | **CERRADA POR EVIDENCIA** para CA-V11-07 y para el fallo cerrado de espacio | R-10 y R-11: RSS plano (45,5 MiB a 1,3 GiB, < 68 MiB) con hashes idénticos; R-07: `disk_usage` con `OSError` produce `UnsupportedFormatError` y **no** crea destino. **Salvedad honesta:** no se simuló un disco físicamente lleno (P-34 en sentido estricto) ni un crash real de SO (P-38); Seguridad puede exigir esos dos escenarios para agotar formalmente la condición. F-05/F1-05 siguen sin concederse. |
| **C-04** | **CERRADA POR EVIDENCIA** para la batería adversarial ejecutada | R-02/R-03/R-05: ciphertext, commit y contador del nonce manipulados convergen en el **mismo** `AuthenticationError` (nunca `UnsupportedFormatError`); R-01: 113 passed, 2 skipped; R-12: 53 passed, 2 skipped en el subconjunto v1.0. Quedan fuera de alcance P-34 real y P-38. |
| **C-08** | **CERRADA POR EVIDENCIA** en cuanto a indistinguibilidad y ausencia de filtraciones | R-05 + R-07: la autenticidad y la clase formato/cota producen mensajes distintos y verificables; R-13: clave, nonce y `commit_tag` sembrados no aparecen en los logs; R-08: `StreamingNotApprovedError` ya describe el estado de aprobación pendiente, dentro de la clase «estado del producto», no de autenticidad (resuelve QA-04). |

En síntesis: **las cuatro condiciones pueden cerrarse por evidencia de esta re-verificación**, con ratificación formal pendiente de Seguridad y con las salvedades P-34/P-38 y F1-05 indicadas.

## 5. Veredicto

> ## **APROBADO**

Los 13 casos de re-verificación pasan con comando real, incluida la medición de 1,3 GiB que motivaba el único FAIL del acta anterior. QA-01 está resuelto; QA-03 y QA-04 también; H-1..H-7 están verificados en el código actual. La barrera de producto permanece intacta y no se activó en ningún momento (`STREAMING_APPROVED=False` en disco; conmutaciones solo en memoria).

Este veredicto es **exclusivamente el dictamen QA sobre el ciclo 1 de corrección**. No sustituye la ratificación de Seguridad de C-01/C-03/C-04/C-08, ni la puerta F1-05 del CO (que sigue sin concederse: los dos SKIP originales y el rechazo de la CLI [10] permanecen). Tampoco afirma la ejecución de P-34 con disco físicamente lleno ni de P-38 con crash real de SO.

## 6. Trazabilidad y alcance

- Evidencia: `<HOME>/.hermes/cache/scratch/blackvault-qa-reverify/` contiene `pytest.txt`, `probe_core.py`/`.txt`, `large_probe.py`/`.txt`, `memory_16_64.txt`, `v10_regression.txt` y el directorio `work/` con el contenedor sintético y las variantes manipuladas.
- El estado de `git status --short src tests` antes y después de la auditoría es idéntico: todos los cambios son preexistentes al ciclo de corrección; **ningún archivo de código o test fue modificado por esta auditoría**.
- No se hizo commit, push ni publicación. No se activó la barrera en el producto. Este acta no afirma ningún resultado sin comando real ejecutado y registrado.
