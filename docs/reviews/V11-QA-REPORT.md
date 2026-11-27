# BLACKVAULT v1.1 — Acta de Auditoría QA Independiente

- **Documento:** `docs/reviews/V11-QA-REPORT.md`
- **Rol:** QA Engineer — Departamento de Ingeniería (Hermes). Auditoría independiente de la implementación v1.1.
- **Fecha:** 2026-11-27 (CST, UTC-06:00).
- **Régimen:** **SOLO LECTURA sobre el código**. No se corrigió código, no se instalaron dependencias, no se modificaron tests ni actas previas. Único archivo escrito en el repositorio: el presente acta. Los scripts de prueba residen fuera del repositorio, en `$TMPDIR/blackvault-qa/`.
- **Datos:** 100 % sintéticos, generados bajo `<HOME>/.hermes/cache/scratch/blackvault-qa/`. **Nunca** se leyó, cifró ni modificó `<HOME>/Downloads/Photos/Photos-1-001`.
- **Barrera:** `settings.STREAMING_APPROVED = False` y `require_approval()` intactos. La conmutación a `True` se hizo **solo en memoria** dentro de los scripts de auditoría; se restauró al final. Ninguna CLI ni servicio la activa.

## 1. Entorno verificado (salida real)

```console
$ cd <HOME>/Desktop/BlackVault
$ .venv/bin/python --version
Python 3.14.9
$ PYTHONPATH=src .venv/bin/python -c "import cryptography,pytest;print(cryptography.__version__,pytest.__version__)"
46.0.7 8.4.2
$ uname -m ; sw_vers -productVersion
x86_64
15.8.2
$ grep -n 'STREAMING_APPROVED' src/blackvault/config/settings.py
22:STREAMING_APPROVED = False
$ grep -n 'require_approval()' src/blackvault/core/streaming.py
75:    require_approval()  # barrera: se ejecuta SIEMPRE antes que cualquier lógica
130:    require_approval()  # barrera: se ejecuta SIEMPRE antes que cualquier lógica
```

Documentos leídos sin modificar: `docs/spec/BLACKVAULT-V1.1-SPEC.md` (§18, §19 y fijaciones §15.4), `docs/evidence/V11-F3-TESTS.md`, `docs/evidence/V11-F2-VERIFICATION.md`, `docs/reviews/V11-SEC-DESIGN-DECISION.md`, `DECISIONS.md` (puntos 9-11 y v1.1-2..8).

## 2. Resumen ejecutivo

| Concepto | Valor observado |
|---|---|
| Casos de auditoría ejecutados | **33** |
| PASS | **32** |
| FAIL | **1** (Q1 — RSS de 1.3 GiB frente al umbral escrito de CA-V11-07) |
| SKIP | 2 (las dos pruebas originales de `test_streaming.py`, por decisión de Seguridad) |
| NO EJECUTADO / BLOQUEADO | 3 (P-34, P-38 y cifrado del directorio real de 708 archivos, prohibido por el encargo) |
| Resultado de la batería instalada | `108 passed, 2 skipped in 5.41s`, exit 0 (reproduce el acta F3) |
| Veredicto | **APROBADO CON CONDICIONES** |

## 3. Tabla de casos (comando · entrada · salida real recortada · hash · resultado)

Todas las salidas son extractos literales de `$TMPDIR/blackvault-qa/*.txt` y de los JSON de evidencia (`qa_battery_results.json`, `qa_folder_results.json`, `qa_large_results.json`).

| ID | Caso | Comando / entrada | Salida real recortada | SHA-256 (cuando aplica) | Resultado |
|---|---|---|---|---|---|
| G1 | Las 13 pruebas originales siguen pasando | `.venv/bin/python -m pytest -q` | `....ss.... [65%] .... [100%]` · `SKIPPED [1] tests/unit/test_streaming.py:11` y `:16` · `108 passed, 2 skipped in 5.41s` · `EXIT=0` | — | **PASS** |
| G2 | Archivo REAL 1.3 GiB ida/vuelta | `streaming.encrypt_stream/decrypt_stream` con generador de 1 MiB, barrera conmutada en memoria | `size=1395864371 bytes (1.300 GiB)` · `chunk_count=1332` · `cifrado=12.26s descifrado=5.74s` · `container_bytes=1395901761` · `disco libre 9.89 -> 5.3 GiB` | original `b42b171b6de61f5e8b2515938c3ad7944d9e171df638917e415477246c28a2bc` = recuperado `b42b171b…28a2bc` (idéntico); contenedor `4267446e8ec1ac678b0b8a5b7f6f929fa2d1e330f1b590b4f71c00a2990d28e1` | **PASS** |
| G3 | Carpeta con subdirectorios, espacios, vacío y directorio vacío | `FolderService.encrypt_folder` → `decrypt_folder`, árbol sintético | `entradas: antes=8 despues=8` · `rutas: archivo.txt, cero bytes.bin, directorio vacio, foto con espacio.JPG, sub directorio, …/mas profundo/FINAL.TXT, …/ñame-ÜNICODE.dat` · `tree_equal/hashes_equal/original_unchanged/empty_dir_preserved/empty_file_preserved/spaces_and_unicode_preserved = True` | contenedor `.bvault` (2553 B) `918893bbff9830b7e28ca72528ff7f8476d2d061a81b75ef9f384439c3f1a72d` | **PASS** |
| G4a | Rechazo: clave incorrecta | `decrypt_stream(clave invertida, mismo key_id, blob válido)` | `AuthenticationError: Clave incorrecta o archivo manipulado; verificación fallida, no se generó salida.` | blob `8e98d2d6cbbe8e8d5c369cf7b494332ba6fc852ecf98c1134d5082e38c55b421` | **PASS** |
| G4b | Rechazo: 1 byte de chunk manipulado | `byte[header+12+3] ^= 0x01` | `AuthenticationError: Clave incorrecta o archivo manipulado…` (mensaje uniforme) | — | **PASS** |
| G4c | Rechazo: truncado | `decrypt_stream(blob[:-6])` | `AuthenticationError: Clave incorrecta o archivo manipulado…` | — | **PASS** |
| G4d | Rechazo: reordenamiento de chunks | `swap(chunk0, chunk1)`, cabecera sin cambios | `AuthenticationError: Clave incorrecta o archivo manipulado…` | — | **PASS** |
| G4e | Rechazo: duplicación de chunk | `chunk0` duplicado, `chunk_count+1`, `plaintext_len` recomputado | `AuthenticationError: Clave incorrecta o archivo manipulado…` | — | **PASS** |
| G4f | Rechazo: commit modificado | `commit_tag[0] ^= 0x01` | `AuthenticationError: Clave incorrecta o archivo manipulado…` | — | **PASS** |
| G4g | Rechazo: commit reutilizado (P-26) | commit de otra operación con la misma clave | `AuthenticationError: Clave incorrecta o archivo manipulado…` | blob ajeno `dcd6cf82d632f9a994f3c9f6c69fad4e7a22478cb8a87d6726c6ed76203408ef` | **PASS** |
| G4h | Rechazo: versión no soportada | `header.version = 0x0009` | `UnsupportedFormatError: Formato o cota no soportada; no se realizó ninguna operación.` | — | **PASS** |
| G4i | Rechazo: flags reservados | `header.flags = 0x80` | `UnsupportedFormatError: Formato o cota no soportada…` | — | **PASS** |
| G4j | Rechazo: `chunk_size = 0` | `header.chunk_size = 0` | `UnsupportedFormatError: Formato o cota no soportada…` | — | **PASS** |
| G4k | Rechazo: nonce reutilizado / injerto de chunk ajeno | registros de la op. 2 bajo cabecera/nonce de la op. 1, misma clave | `AuthenticationError: Clave incorrecta o archivo manipulado…` | blob ajeno `e621cb0bb8d4a6c7581f38328adf9377005ef2da7b544cd016daa70f4fb8cd94` | **PASS** |
| G5a | Contador global y unicidad de IV | 3 `encrypt_stream` con la misma clave | `starts=[27, 30, 33]; IVs únicos=3/3` (monótono, nunca reiniciado) | — | **PASS** |
| G5b | Reserva crash-safe con quema de rangos | `reserve(3)` → nueva instancia → `reserve(2)`, `peek()` intermedio | `start1=0, peek1=3, start2=3, peek2=5 (rango quemado)` | — | **PASS** |
| G5c | Presupuesto 2^32 y rotación anticipada | `NonceAllocator(budget=4,margin=0).reserve(5)`; `(budget=4,margin=1)` 3+1 | `budget=4294967296; 5>4 -> Presupuesto de invocaciones agotado…; limite=3, 4to -> Presupuesto de invocaciones agotado…` | — | **PASS** |
| G5d | Concurrencia de reservadores | `flock(EX|NB)` externo sobre el `.lock` y `reserve()` | `No se pudo reservar el contador; concurrencia detectada, inténtelo de nuevo.` | — | **PASS** |
| G6 | Archivo vacío `N=1` sin retorno anticipado | `encrypt_stream(b"")` → `decrypt` → tag manipulado → byte añadido | `chunk_count=1, clen_0=0, roundtrip=True, tag=Clave incorrecta o archivo manipulado…, append=Clave incorrecta o archivo manipulado…` | blob `bf53f65ddbc618aac2038180c90b34fd4fb93966ae608fdda8f02768075772ed` | **PASS** |
| G7 | Path traversal en manifiesto **autenticado** | manifiesto forjado `../secreto` cifrado con clave válida → `decrypt_folder` | `UnsafePathError: La ruta no es segura o el tipo de archivo no es regular.; destino=False; escapa=False` | `.bvault` `9c4fe1d21711aa457ea23a2262f7d0a145a69a1e3cb1925203769dc2fc1d8fec` | **PASS** |
| G8 | Cambio concurrente con hook determinista | hook `pre_read` borra `a.txt` tras la enumeración | `hook_activado=1; Clave incorrecta o archivo manipulado…; salida=False; temporales=[]` | — | **PASS** |
| G9 | Promoción con destino existente | `decrypt_folder(replace=False)` y `replace=True` | `defecto=El destino ya existe; se requiere confirmación explícita…; intacto=True; replace=destino-existente; backups=['destino-existente.backup-20261127T195137276017Z']`; ventana documentada en `cli/commands/decrypt_folder.py:20-25` y `files/tree_write.py:87-104` | `.bvault` `1092cedf592f3babbead0aa3dc33b2e273b095d6cfa14e162de79d1e13cf5e10` | **PASS** |
| G10a | Logs sin claves, nonces ni etiquetas | grep hex y Base64 de clave, nonce sembrado `de:ad:be:ef` y `commit_tag` en `BLACKVAULT_LOG_DIR` | `log=…/battery/logs/blackvault.log (581 bytes); filtraciones=[]; eventos=decrypt_ok,encrypt_ok` | — | **PASS** |
| G10b | Mensaje uniforme de autenticidad | comparación de `.message` en 8 causas (clave, chunk, truncado, reorden, dup, commit modificado, commit reutilizado, nonce reutilizado) | `8 causas; mensajes distintos=1; valor=Clave incorrecta o archivo manipulado; verificación fallida, no se generó salida.` | — | **PASS** |
| G10c | Clase formato/cota distinta de autenticidad | comparación de `UnsupportedFormatError` vs `AuthenticationError` | `formato='Formato o cota no soportada…' | autenticidad='Clave incorrecta o archivo manipulado…'` (distintos) | — | **PASS** |
| G11a | CLI: menú [10]/[11] sin activar barrera | `PYTHONPATH=src .venv/bin/python -m blackvault <<< '00'` | `exit=0; [10]=True; [11]=True; prompt=[00-11]=True` | — | **PASS** |
| G11b | CLI [07] reconoce `.bvault` | `CLI [07] <<< '07\n<ct>\n\n00'` | `exit=0; version: 2; mode: folder-streaming; header_len: 78; metadata_len: 0; chunk_count: 1; entry_count: 1` | — | **PASS** |
| G11c | CLI [06] verifica `.bvault` | `CLI [06] <<< '06\n<ct>\n\n\n00'` con keystore aislado | `[OK] Estructura y cotas verificadas (v2).` · `Formato v2 · AES-256-GCM · ID de clave: 031425364758697a8b9cadbecfe0f102` | — | **PASS** |
| G11d | CLI [10] con barrera de producto | `CLI [10]` con clave existente y confirmación `s` | `[ERROR] El modo streaming está bloqueado hasta la aprobación de Seguridad…; bvault_creado=False` | — | **PASS** |
| G11e | CLI no importa `core/` ni `cryptography` | grep en `src/blackvault/cli/**/*.py` | `18 archivos .py analizados; imports prohibidos=[]` | — | **PASS** |
| G11f | Servicios tras [06]/[07] sobre `.bvault` | `VerificationService.verify_file` + `InfoService.file_info` | `version=2; mode=folder-streaming; metadata_len=0; header_len=78; entry_count=1; chunk_count=1` | — | **PASS** |
| G11g | Barrera por defecto en servicio | `FolderService().encrypt_folder(...)` sin conmutación | `default=False; El modo streaming está bloqueado hasta la aprobación de Seguridad…` | — | **PASS** |
| Q1 | RSS en archivo de 1.3 GiB (CA-V11-07) | `resource.getrusage(RUSAGE_SELF).ru_maxrss` sobre G2 | `peak_rss=5375 MiB` (5 636 349 952 B) frente a `4 × 1 MiB + 64 MiB = 68 MiB`; umbral superado ≈79× | mismos hashes de G2 | **FAIL** |

**Observación sobre Q1:** el valor es una medición real con `/usr/bin/time` equivalente (`ru_maxrss` en macOS, bytes). La spec §9/RNF-14 y CA-V11-07 definen el umbral `RSS_pico ≤ 4 × chunk_size + 64 MiB` y declaran que «el criterio falla si el valor observado excede el umbral». El valor observado lo excede. La spec también dice que el umbral es propuesta a validar con medición real (C-03); este acta aporta esa medición. La causa observable es que `core/streaming.py` materializa el payload completo en memoria (`_materialize_chunks`, `records`, `plaintexts`) en lugar de mantener memoria acotada a `O(chunk_size)`.

## 4. Hallazgos

| ID | Severidad | Hallazgo | Evidencia | Impacto |
|---|---|---|---|---|
| QA-01 | **ALTO** | Memoria no acotada durante streaming de archivo grande | Q1: 5375 MiB observados frente a 68 MiB de CA-V11-07; G2: `chunk_count=1332` con `chunk_size=1 MiB` | CA-V11-07 falla tal como está escrito; C-03 no puede cerrarse. Requiere decisión de Seguridad/CTO: revisar el umbral con medición real o cambiar el modelo a E/S por chunk con memoria acotada. |
| QA-02 | BAJO | Las dos pruebas originales de streaming siguen en SKIP | G1: `SKIPPED [1] …:11` y `:16`, «pendiente de aprobación de Seguridad» | Es el estado previsto por el dictamen; no es un fallo. Debe permanecer SKIP mientras F1-05 no se conceda. |
| QA-03 | INFORMATIVO | `settings.VERSION` sigue siendo `"1.0.0"` mientras el formato nuevo usa `FORMAT_VERSION_V2 = 2` | `src/blackvault/config/settings.py:6` y `:29` | Coherencia documental; no afecta a las pruebas ejecutadas. |
| QA-04 | INFORMATIVO | `StreamingNotApprovedError` conserva el texto «no está implementado en v1» aunque exista código v1.1 tras la barrera | `errors/exceptions.py:34-38`; salida de G11d | Pertenece a la clase «estado del producto» de §14.1, no a la de autenticidad; no rompe G10b, pero Seguridad debe pronunciarse al cerrar C-08. |

No se encontró ningún fallo funcional en los 32 casos PASS: integridad, autenticidad, uniformidad de mensajes, nonce global/crash-safe, rutas de carpetas, traversal, hook concurrente, destino existente, logs y CLI se comportaron según la spec.

## 5. No ejecutado (con motivo)

| Caso spec | Motivo |
|---|---|
| P-34 — espacio libre insuficiente | No incluido entre las pruebas obligatorias del encargo; no se simuló llenado de disco. Queda pendiente para C-03. |
| P-38 — crash real del proceso durante promoción | Se cubrió la limpieza de staging con hook determinista (G8 y `AtomicTreeWriter`), pero no un crash de SO. |
| P-27 sobre los 708 archivos / 1.3 GB reales | **Prohibido explícitamente** por el encargo. Se sustituyó por G2 (1.3 GiB sintético) y G3 (carpeta sintética con línea base fechada en `baseline.json`). |
| Medición `/usr/bin/time -l` sobre 1.3 GB | Se registró `ru_maxrss` real equivalente; ver Q1. |

## 6. Conclusión sobre las condiciones C-01, C-03, C-04 y C-08

QA emite **dictamen de evidencia**; el cierre formal de condiciones de Seguridad y la puerta F1-05 siguen siendo competencia de Seguridad y del CO respectivamente.

| Condición | Estado por evidencia de esta auditoría | Fundamento |
|---|---|---|
| **C-01** | **CERRADA POR EVIDENCIA** (pendiente de ratificación formal de Seguridad) | G5a/G5b/G5c/G5d verifican en código del producto: contador global monótono por clave, IV únicos entre operaciones, reserva persistida con `fsync` antes de emitir (rango quemado tras crash), presupuesto `2^32` con rotación anticipada y concurrencia fail-fast. Decisión v1.1-2 registrada en `DECISIONS.md` §43. |
| **C-03** | **NO CERRADA — PARCIAL** | Hay evidencia real de cotas y espacio (G2 con `STREAM_MAX_FILE_SIZE=2 GiB`, G4h/G4i/G4j, disco libre medido), pero **Q1 FAIL**: RSS 5375 MiB ≫ 68 MiB. Falta además P-34. F-05 permanece abierta. |
| **C-04** | **CERRADA POR EVIDENCIA** para la batería adversarial ejecutada (pendiente de ratificación formal y de P-34/P-38) | G4a..G4k, G6, G7, G8, G9 ejecutados **con el código del producto** y barrera conmutada solo en memoria: 29/29 PASS en la batería de la auditoría, además de `108 passed, 2 skipped` en G1. Quedan fuera de alcance P-34 y P-38, que Seguridad debe evaluar antes de dar por agotada la condición. |
| **C-08** | **CERRADA POR EVIDENCIA** en cuanto a indistinguibilidad (pendiente de ratificación formal de Seguridad) | G10b: 8 causas de autenticidad → **un único mensaje**; G10c: la clase formato/cota produce mensaje operativo distinto; G10a: sin filtración de secretos. El mensaje propio de `StreamingNotApprovedError` permanece en la clase «estado del producto» de §14.1 (QA-04); Seguridad debe confirmar ese encuadre al firmar el cierre. |

**En síntesis:** quedan cerradas **por evidencia** C-01, C-04 y C-08, con ratificación formal pendiente; **C-03 permanece abierta** por QA-01 y por la falta de P-34.

## 7. Veredicto

> ## **APROBADO CON CONDICIONES**

La implementación v1.1 es funcionalmente correcta en todos los casos obligatorios ejecutados (32 PASS) y conserva la barrera de producto intacta. No se aprueba sin condiciones porque el criterio medible CA-V11-07 falla con medición real (QA-01).

Condiciones para el dictamen final:

1. **C-03 / CA-V11-07:** revisar con Seguridad y CTO el umbral de RSS o reformular el modelo para memoria acotada; volver a medir antes de dar por cerrada la condición.
2. **P-34 y P-38:** ejecutar y documentar antes de agotar C-04 por completo.
3. **Ratificación de Seguridad:** C-01, C-04 y C-08 disponen de evidencia de producto, pero el acta de cierre formal es competencia de Seguridad; QA-04 debe resolverse expresamente en ese acta.
4. **F1-05:** la puerta del CO sigue sin concederse. `STREAMING_APPROVED` permanece `False`; las dos pruebas originales siguen en SKIP y la CLI [10] continúa rechazando la operación.

---

**Trazabilidad de evidencia:** `<HOME>/.hermes/cache/scratch/blackvault-qa/` contiene `pytest.txt`, `qa_battery.txt`, `qa_folder.txt`, `qa_large.txt`, `qa_battery_results.json`, `qa_folder_results.json`, `qa_large_results.json` y los tres scripts ejecutados. Este acta no afirma ningún resultado sin comando real ejecutado y registrado.
