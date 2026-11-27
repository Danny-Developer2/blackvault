# BLACKVAULT v1.2 — Acta de QA independiente (evidencia real)

- **Documento:** `docs/reviews/V12-QA-REPORT.md`
- **Rol:** QA Engineer — Departamento de Ingeniería (Hermes). Auditoría independiente.
- **Fecha:** 2026-11-27 (CST, UTC-06:00). Repositorio: `<HOME>/Desktop/BlackVault`, rama `main`, sin commit ni publicación.
- **Régimen:** **SOLO LECTURA del código.** No se ha corregido, instalado ni modificado código, spec, decisiones ni actas previas. **Único archivo escrito en el repositorio: el presente acta.**Los datos sintéticos y sus resultados se crearon fuera del repositorio, en `$TMPDIR`; el volumen temporal se limpió al terminar.
- **Leídos:** `docs/spec/BLACKVAULT-V1.2-SPEC.md` (614 líneas), `docs/reviews/V12-SEC-DESIGN.md` (C-1..C-8, 168 líneas), `docs/evidence/V12-F3-TESTS.md` (81 líneas), `DECISIONS.md` (puntos 14-17) y código actual (`settings.py`, `errors/exceptions.py`, `files/{space,paths,safe_write}.py`, `core/streaming.py`, `integrity/{format,verifier}.py`, `services/{encryption,decryption,verification,info,folder}_service.py`, `bench.py`, `logging/secure_logger.py`, tests v1.2 y documentación de usuario).
- **Convenciones:** `[REAL]` = comando ejecutado y salida observada por este auditor. `[OBSERVADO]` = estado leído en código/documentos. `[CONDICIÓN]` = requisito(documental/gobernanza) pendiente. `[PENDIENTE]` = no ejecutado.

> **Veredicto: APROBADO CON CONDICIONES.**
> La implementación v1.2 **supera todas las pruebas funcionales, de memoria, de mensajes y adversarias ejecutadas**, sin hallazgos criptográficos ni de seguridad en código. No se aprueba sin reservas porque subsisten tres condiciones no bloqueantes de código: (i) desincronización documental de la cota (README y SECURITY-LIMITATIONS aún dicen 2 GiB), (ii) falta de documentación del comportamiento con symlinks en `[01]`/`[02]` (C-7), y (iii) `P-V12-REAL` sigue **PENDIENTE** y no se ha ejecutado sobre datos reales.

---

## 1. Entorno real y espacio

```text
[REAL] $ .venv/bin/python --version
Python 3.14.9

[REAL] $ .venv/bin/python -m pip show cryptography pytest rich PyNaCl | grep -E '^(Name|Version):'
Name: cryptography   Version: 46.0.7
Name: pytest         Version: 8.4.2
Name: rich           Version: 14.2.0
Name: PyNaCl         Version: 1.6.2

[REAL] $ df -h <HOME>/Downloads     # al iniciar la auditoría
/dev/disk1s1 177Gi 137Gi 21Gi 87% /System/Volumes/Data

[REAL] $ df -h <HOME>/Downloads     # tras la batería (2.1 GiB + contenedor + restauración)
/dev/disk1s1 177Gi 145Gi 11Gi 93% /System/Volumes/Data

[REAL] $ df -h <HOME>/Downloads     # tras limpiar los temporales sintéticos
/dev/disk1s1 177Gi 137Gi 20Gi 88% /System/Volumes/Data
```

SO: macOS 15.8.2. Los directorios de prueba (`$TMPDIR/bv-v12-qa-*`) se eliminaron al final; se conservaron solo los archivos JSON/log de evidencia en el área de trabajo del auditor. La suite `pytest` generó sus artefactos habituales en `tests/evidence/darwin/` (ruta ignorada por `.gitignore`): efecto colateral del comando obligatorio, no una edición del repositorio por este auditor.

---

## 2. Tabla de casos ejecutados (caso / resultado / salida real)

| # | Caso | Resultado | Salida real observada |
|---|---|---|---|
| QA-01 | Batería completa `pytest -q` | **PASA** | `.venv/bin/python -m pytest -q` → `........ [47%] ... [100%]` / **`151 passed in 45.21s`**, `EXIT=0`. **0 skipped, 0 failed.** Coincide con lo esperado (151/0). |
| QA-02 | Archivo individual >2 GiB: `[01]`/`EncryptionService` → `[02]`/`DecryptionService`, hash y RSS | **PASA** | Entrypoint no interactivo `python -m blackvault.bench --hook bv_v12_measure` + `--chunk-size 4194304`. Fuente sintética dispersa de **2 254 857 830 bytes (2,1 GiB)**. SHA-256 origen y recuperado: `7f847c665cb6e75f1da552049ec54cc28b356155f7d2fe34317778235914b474` (idéntico). Salida `grande_file.dec` (sufijo `_file.dec`). `verify`: `verificado: v2 · kind=1 · chunks=538`. `exits: encrypt=0, verify=0, decrypt=0`. RSS pico: cifrar **44 052 480**, verificar **43 782 144**, descifrar **43 929 600** bytes; umbral `4×4 MiB + 64 MiB = 83 886 080`. **0 temporales residuales.** |
| QA-03 | Fixtures ISO/ZIP/HEIC/MP4 renombradas, una >64 MiB | **PASA** | 4/4 aceptadas sin rechazo por tipo: `sample.iso` 68 157 441 B (65 MiB+1), `sample.zip`/`sample.heic`/`sample.mp4` 1 048 576 B cada una. Todas: `.bvault`, `kind=1`, `entry_count=0`, `hash_identico=True`, recuperadas como `*.iso_file.dec`, etc. Sin sniffing. 0 temporales. |
| QA-04 | `.bvault` v2 / `.enc` v1 sin degradación; sufijos sin colisión | **PASA** | `.enc` v1 auténtico (cabecera v1): versión leída `1`, bytes originales intactos, SHA-256 idéntico tras `[02]`, `verify` devuelve versión `1`, **0 archivos `.bvault` convertidos**, salida `documento.txt.dec`. Sufijos: `x.bvault`→`x_file.dec`; `x.bvault` (carpeta)→`x_restored`; `x.enc`→`x.dec`; cifrar `x.dat`→`x.dat.bvault`. **4 rutas distintas, sin colisiones.** |
| QA-05 | `InsufficientSpaceError`: texto exacto y variante `OSError`; factor 2.0/1.0/<1.0; sin temporales | **PASA** | Con `disk_usage` simulado en 100 B y `estimated=1000, F=1.0`: «Espacio insuficiente: se requieren 67109864 bytes (≈0.06 GiB, factor actual F=1.0), hay 100 bytes libres (≈0.00 GiB) en `<dir>`. Libere al menos 67109764 bytes o elija otro destino. No se realizó ninguna operación.» → **idéntico al texto fijado** (`V12-SEC-DESIGN.md` §3.2, con `Z` = directorio consultado). Variante `OSError`: «Espacio insuficiente: no se pudo determinar el espacio libre en `<dir>` (factor actual F=2.0). No se realizó ninguna operación.» → **idéntica, sin cifras inventadas**. Default: `SPACE_FACTOR_DEFAULT=2.0`; requerido con F=2.0 → 67 110 864 B; con F=1.0 → 67 109 864 B (margen 64 MiB conservado). `F=0.9` rechazado: «Factor de espacio inválido: F=0.9; se requiere un valor >= 1.0… No se realizó ninguna operación.». Con factor 0.9 y `validate_input_file` sustituido por un centinela: **rechazo antes de leer**, sin salida ni temporales. |
| QA-06 | Tres clases de mensaje y secretos en logs | **PASA** | Mensajes distintos: espacio (arriba), formato/cota «Formato o cota no soportada; no se realizó ninguna operación.», autenticidad «Clave incorrecta o archivo manipulado; verificación fallida, no se generó salida.». Sembrados clave, nonce `deadbeef` y `commit_tag`; búsqueda en hex y Base64 en el log aislado: **6/6 búsquedas sin coincidencias**. `key_id` público sí aparece (permitido). |
| QA-07 | `[06]` autentica v2 individual y rechaza contenido modificado; `[07]` sin clave | **PASA** | Contenedor íntegro: `valid=True`, `version=2`. Chunk modificado → `AuthenticationError` uniforme, sin salida. `[07]` sin clave: `autenticidad='sin verificar'`, `confiable=False`, `verified=False`, con advertencia «Campos sin verificar… use [06] con la clave para verificar.». Con clave: `autenticidad='verificada'`, `confiable=True`; con archivo manipulado y clave: rechazo uniforme. Espía sobre `_authenticate_stream`: **una sola llamada, `sink=None`** (una sola autenticidad; sin `require_approval()` en la ruta de verificación). 0 temporales. |
| QA-08 | Adversario: clave incorrecta, manipulación, truncado, bytes añadidos, commit, reordenamiento, índice | **PASA** | 7/7 casos → exactamente «Clave incorrecta o archivo manipulado; verificación fallida, no se generó salida.»; **7/7 sin salida parcial** (`*_file.dec` ausente); 0 temporales. Incluye índice de chunk modificado y clave distinta con el mismo `key_id`. |
| QA-09 | `P-V12-REAL` sobre `Photos-1-005` | **PENDIENTE (no ejecutada)** | `df -h` documentado en §1. Comprobación adicional: `ls -ld <HOME>/Downloads/Photos/Photos-1-005` → **«No such file or directory»** en el entorno actual. No se cifró ni restauró ninguna carpeta real; no se afirma resultado alguno. |

**Nota de metodología:** en el primer arnes de QA dos aserciones fallaron por error del propio arnes (se comparó `{Z}` con la ruta completa del archivo en vez del directorio consultado por `disk_usage`, y se parseó el JSON de RSS solo para `decrypt`). Ambas se corrigieron y **se repitieron con comandos reales**: los resultados mostrados arriba son los de la repetición correcta (`bv-v12-qa-rerun-results.json`). No fueron defectos del producto.

---

## 3. Conclusión sobre C-1..C-8 (dictamen `V12-SEC-DESIGN.md` §4)

| ID | Condición | Estado verificado por QA | Base real |
|---|---|---|---|
| **C-1** | Cota 8 GiB por defecto, sin eliminar; D-9 registrada | **CUMPLIDA en código/gobernanza; CONDICIÓN documental** | `settings.py:41-43` = `8 * 1024 ** 3`, configurable; `DECISIONS.md:48` (punto 16). QA-02 demuestra >2 GiB sin `UnsupportedFormatError`. Pero `README.md:164,194` y `docs/SECURITY-LIMITATIONS.md:58` siguen afirmando 2 GiB por defecto (hallazgo QA-V12-01). |
| **C-2** | `InsufficientSpaceError` texto exacto, antes del temporal, variante `OSError`, sin secretos/oráculo | **CUMPLIDA** | QA-05 y QA-06: texto byte a byte, sin cifras en `OSError`, sin temporales, sin secretos; `exceptions.py:98-107` es subclase directa de `BlackVaultError`. |
| **C-3** | Guarda única `files/space.py::ensure_free_space`, tres llamadores, antes de temporales | **CUMPLIDA** | `grep` real: único `disk_usage(` del producto en `space.py:67`; llamadas en `encryption_service.py:51`, `decryption_service.py:43,67`, `folder_service.py:122,152`. QA-05 confirma rechazo previo a lectura/temporal. |
| **C-4** | `.bvault` v2 / `.enc` v1; sufijo propio y determinista de `[02]` (D-10) | **CUMPLIDA** | `paths.py:29-52,86-94`; `DECISIONS.md:48`; QA-04: 4 sufijos sin colisión. |
| **C-5** | `[06]`/`[07]`: una sola autenticidad streaming, sin RAM completa, sin `require_approval()`, `[07]` sin campos fiables sin verificar | **CUMPLIDA** | QA-07 (un solo `_authenticate_stream`, `sink=None`; etiqueta «sin verificar»); `verifier.py:49-59`; `streaming.py:304-317`. `require_approval()` solo en las cuatro funciones de cifrado/descifrado (`streaming.py:161,183,256,274`) y en `[10]`/`[11]` (`folder_service.py:91,144`). |
| **C-6** | Factor default 2.0, mínimo 1.0, rechazo operativo <1.0 antes de leer, riesgo documentado, margen 64 MiB | **CUMPLIDA** | QA-05; `settings.py:48-64`; `README.md:23` y `docs/USER-MANUAL.md:47` documentan el riesgo. Residuo documental general de C-1 (QA-V12-01). |
| **C-7** | Sin sniffing/filtro; rechazo estricto de symlinks en `[10]`/`[11]`; documentar symlinks en `[01]`/`[02]` | **CUMPLIDA en código; CONDICIÓN documental** | QA-03 (4/4 fixtures); `paths.py:15-26` usa `resolve(strict=True)` + `is_file()` sin inspeccionar contenido; `walk.py` rechaza no regulares en carpetas. Falta documentar que un symlink a archivo regular **sí se acepta** en `[01]`/`[02]` (hallazgo QA-V12-02). |
| **C-8** | Autorización D-5, registro D-3/D-9/D-10; `P-V12-REAL` no ejecutada; `df -h` verificado | **CUMPLIDA en gobernanza; `P-V12-REAL` PENDIENTE** | `DECISIONS.md:48-49`; §1 y QA-09. El espacio actual (20 GiB) sería suficiente para la guarda de 5.1 GiB (~10.3 GiB), pero la ruta de datos no existe en este entorno y la prueba no se ejecuta. |

**Síntesis C-1..C-8:** **8/8 cumplidos en código y gobernanza**; dos condiciones documentales abiertas (C-1, C-7) y una actividad pendiente por naturaleza (C-8 / `P-V12-REAL`). Ninguna condición implica defecto criptográfico: **SF-1..SF-5 permanecen intactos** (nonce global 32+64, presupuesto 2^32 con reserva atómica, commit HKDF desde clave maestra, `header_len=78` derivado, AAD desde bytes leídos), verificado por lectura de `streaming.py`, `format.py`, `kdf.py` y `nonce.py` y por las pruebas adversarias/streaming ejecutadas.

---

## 4. Hallazgos QA

| ID | Severidad | Hallazgo | Evidencia | Impacto / acción |
|---|---|---|---|---|
| **QA-V12-01** | MEDIA (documental) | Desincronización de la cota: la documentación general sigue declarando `STREAM_MAX_FILE_SIZE` = 2 GiB por defecto mientras el producto usa 8 GiB. | `README.md:164`, `README.md:194`, `docs/SECURITY-LIMITATIONS.md:58`; frente a `settings.py:41-43`, `DECISIONS.md:48` y QA-02. | No afecta cifrado ni mensajes; puede inducir a error operativo. Corregir en la Fase 6 de documentación (fuera del alcance de esta auditoría). |
| **QA-V12-02** | BAJA (documental) | C-7 no documenta el comportamiento de `[01]`/`[02]` con symlinks: `validate_input_file` resuelve el enlace (`resolve(strict=True)`) y `is_file()` acepta un symlink que apunta a archivo regular; el manual solo documenta el rechazo estricto de enlaces en carpetas. | `paths.py:15-26`; `docs/USER-MANUAL.md:120` (solo carpetas). | Añadir una línea al manual. **No introducir un filtro por tipo de contenido**; si se decide rechazar, debe ser `lstat` como cambio de código revisado. |
| **QA-V12-03** | INFORMATIVO / PENDIENTE | `P-V12-REAL` no ejecutada; la ruta histórica `<HOME>/Downloads/Photos/Photos-1-005` no existe en el entorno auditado. | QA-09; `df -h` en §1. | Mantener PENDIENTE. Solo ejecutar con datos presentes, `df -h` previo, `[10]`/`[11]`, `key_id`, 1326/1326 hashes, `[06]`, RSS y versiones; registrar entonces en `DECISIONS.md` y en un acta nueva. |

**No se han encontrado hallazgos de seguridad en código:** sin salida parcial en fallos de autenticidad, sin secretos en logs, sin oráculo de espacio, sin segunda implementación de autenticidad y sin degradación v1.

---

## 5. Veredicto y cierre

> ## APROBADO CON CONDICIONES

La implementación v1.2 está **funcional y criptográficamente conforme** a la spec y al dictamen de Seguridad: 151/151 pruebas pasan, el caso real de >2 GiB funciona con RSS plano y hash idéntico, los cuatro tipos de fixtures se aceptan sin filtro, los tres mensajes están separados y sin secretos, `[06]`/`[07]` autentican por streaming con una sola implementación, y los siete escenarios adversarios se rechazan sin salida. Las condiciones para la aprobación sin reservas son:

1. Sincronizar `README.md` y `docs/SECURITY-LIMITATIONS.md` con la cota de 8 GiB (QA-V12-01 / C-1).
2. Documentar el comportamiento con symlinks en `[01]`/`[02]` (QA-V12-02 / C-7).
3. Mantener `P-V12-REAL` **PENDIENTE** y ejecutarla solo con los datos reales disponibles, `df -h` previo y evidencia completa (QA-V12-03 / C-8).

Ninguna de estas condiciones modifica el formato ni las fijaciones SF-1..SF-5, por lo que **no reabre el dictamen `V12-SEC-DESIGN.md`**. Quedan fuera de esta auditoría la auditoría de Seguridad de código, la revisión de código, el commit y la publicación (esta última exige autorización expresa separada, D-7).
