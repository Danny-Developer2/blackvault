# BLACKVAULT — Informe de QA independiente (Fase 4)

**Documento:** `docs/reviews/QA-REPORT.md`
**Revisor:** QA Engineer — Departamento de Ingeniería (Hermes)
**Fecha:** 2026-11-27 (CST, UTC-06:00)
**Fase:** 4/4 — auditoría independiente de QA, contraste de la afirmación del desarrollador
**Régimen:** SOLO LECTURA sobre el código. No se corrigió código, no se instalaron dependencias, no se modificaron tests ni fuentes. Único archivo escrito dentro del proyecto: el presente acta. Los scripts, datos de prueba y evidencia JSON se crearon fuera del proyecto, en `$TMPDIR/blackvault-qa-*` (`/var/folders/s4/99t2x78s37vcgskvw89kp37m0000gn/T/blackvault-qa-agent/` y `/var/folders/s4/99t2x78s37vcgskvw89kp37m0000gn/T/blackvault-qa-uaa2dryy/`). El único efecto lateral en el proyecto es el registro generado por la propia aplicación en `logs/blackvault.log`, que es precisamente el objeto de la prueba 12.
**SO verificado:** Darwin x86_64, macOS 15.8.2 (`platform.platform()` → `macOS-15.8.2-x86_64-i386-64bit-Mach-O`; `uname -s` → `Darwin`; `uname -m` → `x86_64`; `sw_vers -productVersion` → `15.8.2`).
**Entorno real:** `/Users/ing_juan/Desktop/BlackVault/.venv/bin/python` → Python 3.14.9; cryptography 46.0.7; PyNaCl 1.6.2; pytest 8.4.2; rich 14.2.0; `PYTHONPATH=src`; sin red, sin instalaciones, sin commit/publicación.

## 1. Documentación y alcance leído

- `docs/spec/BRIEF.md` §13 (13 pruebas obligatorias) y §11 (gobernanza: no afirmar resultados sin evidencia).
- `docs/spec/BLACKVAULT-SPEC.md` §18 (CA-01 a CA-15, con declaración condicionada), §19 (estrategia de pruebas, matriz CA ↔ pruebas 1-13), y decisiones pendientes 2, 3 y 5.
- `docs/evidence/F3-TESTS.md` (acta del desarrollador: 36 recolectadas, **34 passed, 2 skipped**, streaming SKIP por «pendiente de aprobación de Seguridad»).
- `docs/reviews/SEC-FORMAT-REVIEW.md` (veredicto **APROBADO CON CONDICIONES**; decisión operativa: **streaming NO PUEDE implementarse todavía**; 2 pruebas de streaming en SKIP; hallazgos F-01 a F-12; condiciones C-01 a C-08).

**Contraste de la afirmación del desarrollador:** se ejecutó de forma independiente `.venv/bin/python -m pytest -q -rs` con `PYTHONPATH=src`. Salida literal (recortada):

```text
..................................ss                                     [100%]
=========================== short test summary info ============================
SKIPPED [1] tests/unit/test_streaming.py:11: pendiente de aprobación de Seguridad
SKIPPED [1] tests/unit/test_streaming.py:16: pendiente de aprobación de Seguridad
34 passed, 2 skipped in 1.43s
```

La afirmación de `F3-TESTS.md` **se confirma** en número y motivo de los SKIP. No se da por buena sin ejecución: se reprodujo con comando propio.

## 2. Metodología

Se escribieron dos sondas independientes (no importan ni reutilizan los tests del desarrollador; usan la API pública del producto y la CLI real):

| Sonda | Propósito | Evidencia |
|---|---|---|
| `$TMPDIR/blackvault-qa-agent/qa_api_probe.py` | Cifrado/descifrado, adversario cripto, archivos, logs, nonce, versión, barrera de streaming | `$TMPDIR/blackvault-qa-uaa2dryy/qa-evidence.json` |
| `$TMPDIR/blackvault-qa-agent/qa_cli_probe.py` | CLI real por entrada de tubería con `subprocess.run(..., capture_output=True)` | `$TMPDIR/blackvault-qa-agent/cli/cli-evidence.json` |

Las claves de prueba se generaron con `KeyService.generate_key()` (`os.urandom`), se guardaron en almacenes temporales fuera del proyecto y **no se imprimen ni se incluyen en esta acta**: en las evidencias de CLI todo Base64 de clave fue sustituido por `[REDACTADO]` (7 secretos redactados). Sólo se registran hashes SHA-256, tamaños, mensajes de error públicos e identificadores de clave (`key_id`), que el formato define como dato no secreto.

## 3. Batería obligatoria (pruebas 1-13 del BRIEF §13)

| ID | Prueba / requisito | Comando ejecutado | Salida / evidencia recortada (real) | Resultado | Severidad |
|---|---|---|---|---|---|
| QA-01 | P1 Cifrado correcto (RF-01, CA-03/CA-06) | `EncryptionService().encrypt_file(src, key)` sobre 4096 B; inspección de cabecera | `enc_size=4169` = `57+4096+16`; `magic_ok=true`; `original_unchanged=true`; `sha256_original=c8f5d034…ecf193` | **PASS** | — |
| QA-02 | P2 Descifrado correcto (RF-02) | `DecryptionService().decrypt_file(enc, key)` | `dec_file=qa01-original.bin.dec`, `tamano_recuperado=4096` | **PASS** | — |
| QA-03 | P3 Hash original vs recuperado (CA-03) | `sha256(original)` vs `sha256(recuperado)` | `c8f5d0341d54d951a71b136e6e2afcb14d11ed8489a7ae126a8fee0df6ecf193` en ambos; `coinciden=true` | **PASS** | — |
| QA-04 | P4 Clave incorrecta sin salida (CA-05) | `decrypt_file(enc, clave_ajena)` y `decrypt_file(enc, KeyMaterial(os.urandom(32), key_id_original, …))` | `AuthenticationError` en ambos: «Clave incorrecta o archivo manipulado; verificación fallida, no se generó salida.»; `rechazado=true`, `sin_salida_parcial=true` en ambos | **PASS** | — |
| QA-05 | P5 Manipulación de 1 byte (CA-05) | `bytearray(enc)[62] ^= 0x01` (ciphertext) y `[12] ^= 0x01` (`key_id`) → `decrypt_file` | `AuthenticationError` en ambos, mensaje indistinguible del caso QA-04; `sin_salida_parcial=true` | **PASS** | — |
| QA-06 | P6 Truncado (CA-05) | `enc_bytes[:-1]` y `enc_bytes[:len/2]` → `decrypt_file` | `TruncatedFileError`: «El archivo cifrado está truncado o incompleto; no se generó salida.»; `sin_salida_parcial=true` en ambos | **PASS** | — |
| QA-07 | P7 Ruta inexistente (RF-07, RNF-04/13) | `decrypt_file(WORK/'directorio-inexistente/no-existe.enc', key)` | `FileNotFoundBVError`: «La ruta indicada no existe o no es accesible.»; sin traceback, sin fuga de rutas absolutas de sistema | **PASS** | — |
| QA-08 | P8 Archivo vacío (SPEC §19 prueba 8; F-07) | `encrypt_file(archivo_0B)` → `decrypt_file`; además `tag ^= 0x01` → `decrypt_file` | `enc_size=73` (=57+16), `recovered_size=0`, `sha256=e3b0c442…b855` en entrada y salida; tag manipulado → `AuthenticationError`, sin salida parcial | **PASS** | — |
| QA-09 | P9 Archivo grande dentro del límite (CA-07 parcial) | `encrypt/decrypt` de 6 303 744 B (≈6 MiB); luego archivo disperso de `64*1024*1024+1` B → `encrypt_file` | `sha256=97c6bdbb…f840a` igual en original y recuperado, 0.045 s; sobre límite → `FileTooLargeError`: «El archivo supera el límite documentado de 64 MiB. El modo streaming está pendiente de revisión criptográfica (decisión 5); no se procesará.» | **PASS** (modalidad de operación única) | — |
| QA-09b | P9 ruta streaming (decisión 5 / C2) | Verificación de barrera + suite | `STREAMING_APPROVED=false`; `tests/unit/test_streaming.py` 2 × SKIP «pendiente de aprobación de Seguridad»; `core/streaming.py` sin funcionalidad | **SKIP** (esperado, ver V-03) | — |
| QA-10 | P10 Protección ante sobrescritura (RF-10, CA-06) | `encrypt_file(src, key, overwrite=False)` con `.enc` preexistente con centinela | `OverwriteError`: «El archivo de destino ya existe; se requiere autorización explícita…»; `contenido_conservado=true`, `temporales_huerfanos=[]` | **PASS** | — |
| QA-11 | P11 Interrupción / limpieza (RNF-05/06) | `with AtomicWriter(dest): write(parcial); raise RuntimeError('INTERRUPCION-SIMULADA-QA')` | `destino_creado=false`, `temporales_huerfanos=[]`, `directorio_despues=[]` | **PASS** | — |
| QA-12 | P12 No exposición de claves en logs (RNF-02) | Grep sobre `logs/blackvault.log` (102 líneas) del Base64 y del hex de la clave generada por QA | `base64_clave_qa_presente=false`, `hex_clave_qa_presente=false`, `campo_key_b64_presente=false`, `campo_nonce_presente=false`, `tokens_base64_genericos_44chars=0`; `key_id_presente_esperado=true` | **PASS** | — |
| QA-13 | P13 SO soportados — macOS (decisión 2 pendiente) | `platform.platform()`, `uname -s/-m`, `sw_vers -productVersion` | `macOS-15.8.2-x86_64-i386-64bit-Mach-O`; batería completa ejecutada en macOS | **PASS** | — |
| QA-13b | P13 SO soportados — Linux y Windows | Comprobación de disponibilidad en el entorno | `linux_disponible=false`, `windows_disponible=false`; sin evidencia de ejecución en esos SO | **BLOQUEADO** (no disponibles; no se afirma cobertura) | — |

## 4. CLI: interfaz, menú y exposición de claves (CA-01, CA-02, CA-12)

Todos los comandos se ejecutaron con `PYTHONPATH=src`, `NO_COLOR=1` y `BLACKVAULT_KEYSTORE` apuntando a un almacén temporal por escenario, mediante `printf '<entrada>' | .venv/bin/python -m blackvault` (implementado con `subprocess.run(input=…, capture_output=True, text=True)`). Códigos de salida: **0 en los 10 escenarios**.

| ID | Comando (entrada por tubería) | Salida / evidencia recortada (real) | Resultado |
|---|---|---|---|
| CLI-00 | `printf '00\n' \| .venv/bin/python -m blackvault` | Banner ASCII literal (`██████╗…`, `BLACKVAULT SECURITY TOOL`), panel `SYSTEM STATUS` con «Streaming: PENDIENTE DE REVISIÓN DE SEGURIDAD (no implementado)», `MENÚ PRINCIPAL` con las 10 entradas `[01]`…`[09]` y `[00] Exit`, y `Sesión finalizada. BLACKVAULT.`; `sin_traceback=true` | **PASS** |
| CLI-0 | `printf '0\n' \| .venv/bin/python -m blackvault` (caso reportado) | `› Seleccione una opción [00-09]: [ERROR] Opción no reconocida. Introduzca un valor entre 00 y 09.` → segundo menú → EOF → `rc=0`, sin traceback; **no** aparece `Sesión finalizada`. Véase OBS-01 | **PASS** con observación |
| CLI-03 | `printf '03\n00\n' \| …` | `[OK] Clave de 256 bits generada. ID: cc03…9cf`; `[WARN] ADVERTENCIA DE EXPOSICIÓN: mostrar la clave en pantalla puede exponerla…`; `Clave Base64 (respaldo manual): [REDACTADO]`; `pos_advertencia=1390 < pos_clave_base64=1563`; metadatos `AES-256-GCM`, `Creada:` | **PASS** |
| CLI-01 | `printf '01\n<ruta>\n\ns\n00\n' \| …` | `Antes de cifrar: el archivo original NO se modifica…` antes de `[OK] Cifrado completado: <ruta>.enc`; `.enc` de 409 B creado; `ID de clave asociado`; `clave_base64_no_mostrada=true`; advertencia previa **antes** del cifrado (CA-12) | **PASS** |
| CLI-06 | `printf '06\n<enc>\n\n00\n' \| …` | `Integridad y autenticidad verificadas.`; `Formato v1 · AES-256-GCM · ID de clave: …`; sin Base64 de clave | **PASS** |
| CLI-07 | `printf '07\n<enc>\n00\n' \| …` | Panel `ENCRYPTED FILE INFO`: `version: 1`, `plaintext_len: 304`, `mode: single-operation`; sin exponer contenido ni clave | **PASS** |
| CLI-08a | `printf '08\n\n00\n' \| …` | Listado de metadatos con `key_id`, algoritmo y fecha; sin Base64 de clave | **PASS** |
| CLI-08b | `printf '08\n<key_id>\n00\n' \| …` | Panel `KEY INFO (sin material secreto)`: `created_at`, `algorithm: AES-256-GCM`, `version: 1`; `campo_key_b64_ausente=true` | **PASS** |
| CLI-09 | `printf '09\n00\n' \| …` | Panel `SECURITY CONFIGURATION`: «Derivación desde contraseña (Argon2id): NO DISPONIBLE EN V1 hasta decisión del CO (decisión 3)», «Modo streaming: PENDIENTE DE REVISIÓN CRIPTOGRÁFICA; no implementado», «Límite de archivo único: 64 MiB» | **PASS** |
| CLI-ERR | `printf '06\n/ruta/inexistente/qa.enc\n\n00\n' \| …` | `[ERROR] La ruta indicada no existe o no es accesible.`; `sin_traceback=true`; `sin_error_interno_generico=true` | **PASS** |

**No exposición en pantalla:** el Base64 de la clave aparece **únicamente** en la opción `[03]` (petición explícita), y siempre precedido de la advertencia de exposición. Las opciones `[01]`, `[06]`, `[07]`, `[08]`, `[09]` y el manejo de errores no lo mostraron. Resultado: **PASS (CA-12)**.

## 5. Verificaciones adicionales y barrera de streaming

| ID | Verificación | Comando ejecutado | Evidencia recortada | Resultado |
|---|---|---|---|---|
| V-01 | CA-15 nonce único (QA) | 10 × `encrypt_file(overwrite=True)`; extracción de `enc[29:41]` | `muestra=10`, `unicos=10`, `longitud_nonce=12` | **PASS** |
| V-02 | CA-14 versión no soportada | `enc[8:10] = 0x0002` → `decrypt_file` | `UnsupportedVersionError`: «Versión de formato no soportada (2); se requiere la versión 1.»; `sin_salida_parcial=true` | **PASS** |
| V-03 | Barrera de streaming (SEC-FORMAT-REVIEW §1.2) | `streaming.encrypt_stream(b'a', b'b')` invocada directamente | `STREAMING_APPROVED=false`; `StreamingNotApprovedError`: «El modo streaming está bloqueado hasta la aprobación de Seguridad; no está implementado en v1.» | **PASS** |
| V-04 | [06] verificación sin entregar contenido | `VerificationService().verify_file(enc, key)` | `valid=true`, `message=Integridad y autenticidad verificadas.`, `version=1`, `tipo_resultado=VerificationResult` sin atributo `plaintext` | **PASS** |
| V-05 | Suite del desarrollador reproducida | `.venv/bin/python -m pytest -q -rs` | `34 passed, 2 skipped in 1.43s`; SKIP en `tests/unit/test_streaming.py:11` y `:16` con motivo «pendiente de aprobación de Seguridad» | **PASS** (2 **SKIP** esperados) |
| V-06 | No invocación real de streaming | Búsqueda estática en `src/` y lectura de `tests/unit/test_format.py:108-112` | En `src/` sólo aparecen la barrera, mensajes y el flag `STREAMING_APPROVED=false`; en tests, las dos únicas llamadas a `encrypt_stream`/`decrypt_stream` están dentro de `pytest.raises(StreamingNotApprovedError)`. Ninguna prueba ejecuta streaming ni simulación de bloques | **PASS** |
| V-07 | CLI sin cripto (regla del CTO) | Búsqueda de `cryptography\|AESGCM\|core.aead` en `src/blackvault/cli/` | `total_count=0`: la CLI delega en `services/`, sin primitivas criptográficas | **PASS** |

## 6. Observaciones no bloqueantes (sin defectos funcionales)

**OBS-01 — `printf '0\n'` (un solo dígito) no sale por la opción `[00]`. Severidad: BAJA. No es defecto funcional.**
Decisión de QA: el menú documentado enumera `00-09`; `0` **no es una opción válida**, por lo que el mensaje «Opción no reconocida» es la validación correcta. El proceso termina limpiamente con `rc=0` y sin traceback. Único matiz de usabilidad: al agotarse la entrada por tubería (EOF) se sale del bucle sin ejecutar `exit_cmd.run`, por lo que no se imprime `Sesión finalizada. BLACKVAULT.` (comportamiento de `cli/menu.py`: `if not choice: if not sys.stdin.isatty(): break`). Con `00` sí se imprime. Se documenta para que el PM decida si se normaliza `0` como alias y si la salida por EOF debe ser ordenada; **no bloquea la aceptación**.

Pasos para reproducir (evidencia ya registrada en CLI-0/CLI-00):

```bash
cd /Users/ing_juan/Desktop/BlackVault
export PYTHONPATH=src NO_COLOR=1
printf '0\n'  | .venv/bin/python -m blackvault | tail -6   # [ERROR] Opción no reconocida … rc=0, sin 'Sesión finalizada'
printf '00\n' | .venv/bin/python -m blackvault | tail -4   # Sesión finalizada. BLACKVAULT. rc=0
```

**OBS-02 — ejecución desde entorno limpio.** `python -m blackvault` requiere `PYTHONPATH=src` (sin él: `No module named blackvault`), y en el árbol del proyecto **no existe `README*`**. CA-10 (documentación mínima y ejecución siguiendo sólo el README) queda por tanto sin satisfacer. No forma parte de las 13 pruebas obligatorias, pero debe cerrarse antes de publicar.

**OBS-03 — cobertura condicionada.** La prueba 9 sólo se ha verificado en la modalidad de operación única; el procesamiento por bloques sigue bloqueado por la decisión 5 / condición C2 y por las condiciones C-01 a C-08 de `SEC-FORMAT-REVIEW.md`. La prueba 13 cubre únicamente macOS; Linux y Windows permanecen BLOQUEADOS hasta que el CO resuelva la decisión 2. No se afirma cobertura multiplataforma.

## 7. Resumen y veredicto

| Resultado | Conteo (batería independiente de QA) |
|---|---|
| **PASS** | **27** (13 de la batería obligatoria macOS + 10 de CLI + 4 verificaciones V-01…V-04; V-05…V-07 se contabilizan aparte como suite/revisión estática) |
| **FAIL** | **0** |
| **SKIP** | **2** (streaming: `tests/unit/test_streaming.py:11` y `:16`; motivo «pendiente de aprobación de Seguridad») |
| **BLOQUEADO** | **1** (prueba 13 en Linux/Windows: SO no disponibles) |
| **Defectos críticos / altos** | **0** |

### Veredicto final: **APROBADO CON CONDICIONES**

Se contrastó la evidencia del desarrollador con ejecución propia: las 13 pruebas obligatorias Pasan en la modalidad disponible (macOS, operación única), la CLI respondió correctamente en los 10 escenarios probados, y no se encontró material de clave en logs ni en pantalla salvo en la opción `[03]` con advertencia previa. No hay defectos críticos ni altos. La aprobación no puede ser plena porque persisten tres condiciones externas al código verificadas en este acta: streaming SKIP por decisión de Seguridad pendiente (C2), cobertura multiplataforma sin resolver (decisión 2) y falta de README para ejecución en entorno limpio (CA-10).

### Recomendación al PM

1. Aceptar `F3-TESTS.md` como evidencia reproducible: el recuento `34 passed, 2 skipped` se confirmó de forma independiente.
2. Mantener **streaming en SKIP** y `core/streaming.py` sin funcionalidad hasta que Seguridad cierre C-01…C-08 y el CO resuelva la decisión 5; no presentar CA-07/prueba 9 como superados en su modalidad por bloques.
3. Registrar en `DECISIONS.md` la limitación de plataformas (decisión 2) y no afirmar macOS/Linux/Windows hasta ejecutar la batería en cada SO.
4. Completar el README (CA-10) con versión real del entorno, `PYTHONPATH=src` o empaquetado instalable, comandos y limitaciones conocidas antes de cualquier publicación.
5. Decidir, como mejora menor no bloqueante, si se normaliza `0` como alias de `00` y si la salida por EOF debe imprimir el mensaje de sesión finalizada (OBS-01).
6. Remitir este acta al Code Reviewer y a Seguridad para cerrar CA-09; QA no aprueba su propio trabajo más allá del alcance aquí ejecutado.

**Declaración de integridad:** todos los resultados de esta acta proceden de comandos ejecutados y salidas reales registradas en los dos archivos JSON de evidencia citados en §2. No se ha modificado ningún archivo del proyecto salvo el presente informe; no se ha impreso ni almacenado en este acta material de clave secreta.
