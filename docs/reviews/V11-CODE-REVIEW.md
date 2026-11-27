# BLACKVAULT v1.1 — Revisión independiente de código (Code Review)

**Documento:** `docs/reviews/V11-CODE-REVIEW.md`
**Revisor:** Independent Code Reviewer — Departamento de Ingeniería (Hermes)
**Fecha:** 2026-11-27 (CST, UTC-06:00)
**Objeto:** Auditoría de código de la implementación v1.1 presente en el árbol de trabajo (sin commit: `HEAD` = `e750792` v1.0.0).
**Régimen:** **SOLO LECTURA.** No se ha modificado código, tests, spec, decisiones ni actas de revisión. Único archivo escrito: el presente acta. Se ejecutó `pytest -q` como verificación funcional autorizada; el propio `conftest.py` regeneró sus artefactos automáticos bajo `tests/evidence/darwin/` (mecanismo del arnés de prueba, sin edición manual).

**Documentos leídos íntegramente:** `docs/spec/BLACKVAULT-V1.1-SPEC.md`, `docs/reviews/V11-SEC-DESIGN-DECISION.md`, `docs/reviews/V11-CTO-ARCHITECTURE.md`, `docs/evidence/V11-F3-TESTS.md`.
**Código leído íntegramente:** todo `src/blackvault/` (núcleo, integridad, archivos, servicios, CLI, configuración, errores y logging) y todo `tests/` (unitarias, integración, aceptación y `conftest.py`).

**Convenciones:** `[VERIFICADO]` = comprobado por lectura con cita `archivo:linea` o por ejecución real. `[HALLAZGO CONFIRMADO]` = reproducido con evidencia. `[NO VERIFICADO]` = no puede afirmarse con la evidencia disponible. `[RECOMENDACIÓN]` = propuesta concreta, **no aplicada**.

---

## 1. Veredicto

**APROBADO CON CONDICIONES.**

La implementación reproducida fielmente las fijaciones criptográficas SF-1..SF-5 del dictamen de Seguridad: contador global por clave, presupuesto 2^32 con reserva atómica y `fsync`, HKDF desde la clave maestra, cabecera v2 de 78 bytes derivada del serializador, AAD desde bytes leídos, verificación completa antes de entregar salida y barrera `require_approval()` intacta. La batería real devuelve **108 passed, 2 skipped**. No hay CRÍTICOS ni fallo criptográfico demostrado.

Las condiciones son dos hallazgos **ALTO** que deben resolverse antes de cualquier liberación o activación de la barrera: (i) la verificación [06] de un `.bvault` no comprueba etiquetas ni `commit_tag` y reporta `valid=True` sobre ciphertext manipulado; (ii) el modo carpeta materializa el volumen completo en memoria, incumpliendo la cota RNF-14 y el propósito mismo del streaming. Dos hallazgos MEDIO y tres BAJO completan el registro.

---

## 2. Matriz de verificación (punto por punto)

### 2.1 `core/nonce.py` — SF-1/SF-2, RF-31

- `[VERIFICADO]` Contador **global** de 64 bits por clave, persistido en `ctr-<sha256(key_id)[:32]>.state` y nunca reiniciado por operación: `src/blackvault/core/nonce.py:108-114`, `:135-159`; el propio test encadena dos reservas (`0`, luego `3`) y una tercera instancia continúa en `5` (`tests/unit/test_v11_core.py:117-127`).
- `[VERIFICADO]` Prefijo `R` de 32 bits (`settings.NONCE_PREFIX_LEN = 4`, `src/blackvault/config/settings.py:29`; `random_prefix()` en `nonce.py:58-60`) e IV de 12 bytes = `prefijo || struct.pack(">Q", contador)` (`nonce.py:63-72`, inversa en `:75-81`).
- `[VERIFICADO]` Presupuesto `GCM_INVOCATION_BUDGET = 2 ** 32` (`settings.py:31`) con margen `min(2**16, budget//4)` y rotación anticipada antes de `budget - margin` (`nonce.py:99-106`, `:144-148`); commit contabilizado en la reserva de `count + 1` (`src/blackvault/core/streaming.py:90-94`).
- `[VERIFICADO]` Reserva atómica y crash-safe: `flock(LOCK_EX|LOCK_NB)` con fail-fast (`nonce.py:124-133`), persistencia del nuevo valor **antes** de emitir nonces con `os.fsync(fd)` y `_fsync_dir()` (`nonce.py:150-159`, `:31-42`). El rango se quema: crash posterior no lo devuelve (`nonce.py:87-90`, test `test_v11_core.py:123-127`).
- `[VERIFICADO]` **Sin XOR propio**: la composición es concatenación de bytes (`nonce.py:72`). No aparece `^` ni `base XOR (0||i)`.

### 2.2 `core/kdf.py` — SF-3, RF-32

- `[VERIFICADO]` `derive_commit_key()` usa `HKDFExpand(...).derive(master_key)`, es decir **PRK = clave maestra** (`src/blackvault/core/kdf.py:25-44`). `key_id` y `H_stream` viajan solo dentro de `info` (`:39`), nunca como material de clave (`:28-29`).
- `[VERIFICADO]` Dominio separado exacto `b"BLACKVAULT/COMMIT/v1"` (`kdf.py:14`, `:39`). Uso exclusivo: único llamador es el cálculo/verificación de `commit_tag` (`core/streaming.py:112`, `:162`). Test de dominio y de clave maestra: `tests/unit/test_v11_core.py:162-169`.

### 2.3 `core/streaming.py` — SF-1/SF-3, RF-24/RF-35/RF-36

- `[VERIFICADO]` `AAD_i = "BVCHNK01" || header.raw || uint64_be(i) || uint32_be(clen_i)` (`core/streaming.py:104-107` y `:154-157`), con `AAD_CHUNK_DOMAIN = b"BVCHNK01"` y `COMMIT_DOMAIN = b"BVCMIT01"` definidos en `src/blackvault/integrity/format.py:120-121`. `header.raw` son los bytes leídos, no una re-serialización (`format.py:143`, `:217`).
- `[VERIFICADO]` Tag por chunk gestionado por la librería (`core/streaming.py:108-110`; `src/blackvault/core/aead.py:15-20`). `M_commit` con `BVCMIT01`, `H_stream`, `uint64_be(count)` y `tag_N-1` (`streaming.py:113-118`).
- `[VERIFICADO]` Verificación total antes de entregar salida: se validan todos los chunks (`:152-159`) y el commit (`:161-169`) y solo entonces se hace `return b"".join(plaintexts)` (`:170`).
- `[VERIFICADO]` Sin retorno anticipado en vacío: `_materialize_chunks` usa `[b""]` (`streaming.py:40`, `:46-47`) y la prueba manipula ese único tag y añade un byte (`tests/unit/test_v11_streaming.py:120-129`).
- `[VERIFICADO]` `require_approval()` se invoca **primero** en ambas direcciones (`streaming.py:29-31`, `:75`, `:130`) y `STREAMING_APPROVED = False` por defecto (`settings.py:19-22`). Prueba de barrera: `test_v11_streaming.py:198-203`; el servicio de carpeta queda bloqueado en el producto (`tests/integration/test_v11_folder.py:47-50`).

### 2.4 `integrity/format.py` — SF-4/SF-5, RF-34, BA-V11-03/CTO-5

- `[VERIFICADO]` Unica serialización canónica `HEADER_V2_STRUCT` y `HEADER_LEN_V2 = HEADER_V2_STRUCT.size` = 78, derivado, sin literal 69 (`format.py:117-118`); test aritmético `tests/unit/test_v11_core.py:45-49`.
- `[VERIFICADO]` `kind` explícito en la cabecera y máscara estricta de `flags` (`format.py:123-125`, `:186-189`); `metadata_len == 0` validado (`:192-193`). Cotas antes de cualquier bucle: `:178-210`.
- `[VERIFICADO]` AAD desde `Header.raw` (`:37`, `:143`, `:217`), conservado byte a byte en build/parse (`format.py:159-175`, `:213-230`).
- `[VERIFICADO]` Analizador v1 separado (`parse_header`, `format.py:60-94`) y v2 separado (`parse_header_v2`, `:213-230`), sin conversión: un blob v2 lanzada `UnsupportedVersionError` en el analizador v1 (`tests/unit/test_v11_core.py:101-104`), y un `.enc` v1 se lee y descifra con bytes intactos (`tests/integration/test_v11_folder.py:149-157`).

### 2.5 `integrity/manifest.py` — SF-5, RF-27

- `[VERIFICADO]` `metadata_len = 0` y manifiesto dentro del flujo: `build_header_v2(..., 0)` (`format.py:173`), payload `uint64(len) || manifiesto || contenidos` (`src/blackvault/integrity/manifest.py:84-87`; `src/blackvault/services/folder_service.py:74-75`).
- `[VERIFICADO]` Cotas antes de asignar: `len(entries) > MAX_ENTRIES` (`manifest.py:41-42`), `count > MAX_ENTRIES` antes del bucle (`:58-60`), `path_len` y `offset + path_len` comprobados antes de decodificar (`:68-71`).
- `[VERIFICADO]` Entradas canónicas validadas en `__post_init__` y al parsear (`:29-37`, `:77`), con ruta NFC/`/`/sin `.` ni `..` (`src/blackvault/files/paths.py:42-54`). Directorios vacíos representados con `content_len = 0` y digest cero (`manifest.py:19`, `:33-35`); prueba `tests/unit/test_v11_core.py:174-181` y round-trip de árbol con directorio vacío `tests/integration/test_v11_folder.py:53-65`.

### 2.6 `files/walk.py`, `files/tree_write.py` — RF-28..RF-30, CTO-4

- `[VERIFICADO]` Rutas relativas canónicas y recursión determinista (`src/blackvault/files/walk.py:36-70`); symlinks rechazados con `lstat` sin seguimiento (`:52-56`); tipos no regulares rechazados (`:59-60`).
- `[VERIFICADO]` Instantánea con `mtime_ns` y `(device, inode)` (`:17-33`, `:61-65`), `re-stat` antes y después de la lectura (`:73-90`, `:93-103`); hook determinista inyectado en el servicio, nunca en `core/` (`folder_service.py:57-58,67`; `tests/integration/test_v11_folder.py:99-113`).
- `[VERIFICADO]` Aborto sin salida: el hook Borra el archivo y `revalidate` lanza `AuthenticationError` antes de cualquier `atomic_write_bytes` (`folder_service.py:63-85`), con aserción de ausencia de `.bvault` y temporales (`test_v11_folder.py:109-113`).
- `[VERIFICADO]` `AtomicTreeWriter` separado de `AtomicWriter`: rechazo por defecto si el destino existe (`src/blackvault/files/tree_write.py:54-55`), preparación en el mismo directorio con permisos desde creación (`:56-60`), `fsync` de directorio antes y después del renombrado (`:60`, `:85-86`, `:104`), rollback de la ventana no atómica (`:94-103`, `:113-118`) y limpieza en `__exit__` (`:120-123`).
- `[VERIFICADO]` Re-validación de rutas contra el destino **incluso con manifiesto autenticado** (`folder_service.py:102-105`; `paths.py:57-68`); prueba de `../` forjado y cifrado con la clave correcta: `test_v11_folder.py:82-96`.

### 2.7 `folder_service.py` y CLI [10]/[11] — BA-V11-06, RNF-17

- `[VERIFICADO]` La CLI no importa `core/`, `cryptography`, `keys/`, `files/` ni `integrity/`: adaptadores delgados (`src/blackvault/cli/commands/encrypt_folder.py:1-38`, `decrypt_folder.py:1-34`), despacho en `src/blackvault/cli/menu.py:15,28-29,54-55` y verificación estática por AST en `tests/acceptance/test_cli.py:101-127`.
- `[VERIFICADO]` Delegación a servicios (`encrypt_folder.py:27,35`; `decrypt_folder.py:18,32`), sin lógica criptográfica, con confirmación explícita para sobrescritura y para la vía no atómica.
- `[VERIFICADO]` Mensajes: la clase autenticidad usa un único `AuthenticationError` (`src/blackvault/errors/exceptions.py:81-84`, alias `:126`), distinto del operativo `UnsupportedFormatError` (`:89-92`). Logging con allowlist de campos y redacción de secretos (`src/blackvault/logging/secure_logger.py:19-28`, `:60-64`, `:90-99`); prueba con nonce, tag y clave sembrados en hex/Base64: `test_v11_folder.py:170-188`. **Matiz:** véanse hallazgos 1 y 3.

### 2.8 Calidad de tests v1.1

- `[VERIFICADO]` Cobertura real de los casos nuevos: 26 tests en `test_v11_core.py`, 19 en `test_v11_streaming.py` y 10 en `test_v11_folder.py` = **55** tests v1.1 (`pytest --collect-only -q` ejecutado). Incluyen adversariales (reorden, duplicado, injerto, truncado, bytes añadidos, commit forjado), archivo vacío, traversal autenticado, snapshot concurrente, limpieza de staging, destino existente, v1/v2 y logs.
- `[VERIFICADO]` No hay evidencia inventada: el acta `docs/evidence/V11-F3-TESTS.md:34-56` registra 108/2 y el recuento por archivo coincide con la ejecución real de este revisor (difiere solo la duración: 5.13 s en el acta frente a 4.33 s aquí, variación normal). El propio acta declara lo **no ejecutado** en `:85-90`.
- `[VERIFICADO]` Monkeypatch solo en memoria: `v11_enabled` usa `monkeypatch.setattr(settings, "STREAMING_APPROVED", True)` (`tests/conftest.py:126-131`); no se escribe `settings.py`. `[NO VERIFICADO]` RSS/1.3 GB y crash real de SO (declarado en el acta, y agravado por el hallazgo 2).

### 2.9 Regresiones

- `[VERIFICADO]` v1.0 sigue funcionando: 8 aceptación + 24 integración + 21 `test_format` + 2 SKIP = 55 tests preexistentes; los 2 SKIP conservan su motivo (`tests/unit/test_streaming.py:8-18`).
- `[VERIFICADO]` Salida real de la ejecución de este revisor (`.venv/bin/python -m pytest -q`, `exit_code = 0`):

```console
...............................................................ss....... [ 65%]
......................................                                   [100%]
=========================== short test summary info ============================
SKIPPED [1] tests/unit/test_streaming.py:11: pendiente de aprobación de Seguridad
SKIPPED [1] tests/unit/test_streaming.py:16: pendiente de aprobación de Seguridad
108 passed, 2 skipped in 4.33s
```

---

## 3. Hallazgos

### H-1 — ALTO — La verificación [06] de `.bvault` no autentica el contenido

**Citas:** `src/blackvault/integrity/verifier.py:37-41` (`verify_v2()` solo `parse_header_v2` + `parse_stream_body`), `src/blackvault/services/verification_service.py:17-23` (ruta v2 que usa `verify_v2`), `src/blackvault/cli/commands/verify.py:14-18` (progreso «Verificando integridad y autenticidad...» y `renderer.success(result.message)`), spec `docs/spec/BLACKVAULT-V1.1-SPEC.md:272` (la operación 06 «usa el mismo analizador que el descifrado y descarta la salida»).

**Evidencia reproducida** (sonda en memoria, ciphertext modificado sin tocar estructura):

```
verify_v2(tampered ciphertext): valid= True  message= Estructura y cotas verificadas (v2).
```

`parse_stream_body` comprueba índice, longitud, suma de `clen` y bytes finales (`format.py:245-272`), pero **no verifica ninguna etiqueta ni `commit_tag`**. Un contenedor con un byte de ciphertext manipulado se reporta como válido y la CLI muestra éxito. Riesgo: falsa garantía de autenticidad en el control de verificación; contradice RF-13 y el contrato de la spec. El mensaje devuelto («Estructura y cotas verificadas») es honesto, pero el progreso y el nombre de la operación no lo son.

**Recomendación (no aplicada):** hacer que `verify_v2` ejecute `core.streaming.decrypt_stream(...)` y descarte el plaintext, devolviendo `valid=True` solo tras verificar todos los tags y el commit; alternativamente, renombrar la operación a «verificación estructural» y suprimir el progreso «integridad y autenticidad» para v2. Añadir un test que manipule un chunk de `.bvault` y exija rechazo en [06].

### H-2 — ALTO — El modo carpeta materializa el volumen completo en memoria (RNF-14)

**Citas:** `src/blackvault/services/folder_service.py:61,71,75` (`contents` acumula todos los archivos y `b"".join(contents)`), `:93` (`read_bounded` lee el contenedor entero), `src/blackvault/core/streaming.py:40` (`pieces` con todas las rebanadas), `:100,119` (`records` y `b"".join(records)`), `:150,170` (`plaintexts` y `join` final); cota `RSS ≤ 4 × chunk_size + 64 MiB` en spec `BLACKVAULT-V1.1-SPEC.md:206` y `DEFAULT_CHUNK_SIZE = 1 MiB` en `settings.py:32`.

**Evidencia reproducida** (carpeta sintética de 80 MiB en `/tmp`, sin tocar el repositorio):

```
RSS baseline: 107.5 MiB
RSS peak    : 510.1 MiB
RNF-14 bound (4*1MiB + 64MiB) = 68.0 MiB
exceeds bound: True
```

El pico crece ~402 MiB para 80 MiB de entrada (~5× el volumen). Con el caso del CO (1.3 GB) el patrón es lineal e inviable. Aunque el intérprete ya excede por sí solo la cota de 68 MiB (lo que hace irreales los umbrales actuales), el problema sustantivo es estructural: no hay streaming de extremo a extremo, sino cifrado de un buffer único. `docs/evidence/V11-F3-TESTS.md:88` ya declara que RSS no se midió con 1.3 GB.

**Recomendación (no aplicada):** sustituir la lista `contents` y el `join` por un generador que entregue chunks al pipeline; integrar la serialización del manifiesto como primeros registros y abandonar el payload monolítico; ajustar RNF-14 a una cota realista para Python y añadir un test de escalado que verifique crecimiento acotado al duplicar el volumen.

### H-3 — MEDIO — Oráculo de clasificación de errores al manipular el contador del nonce

**Citas:** `src/blackvault/core/streaming.py:145-146` (`if start + header.chunk_count > settings.GCM_INVOCATION_BUDGET: raise UnsupportedFormatError()`), tabla §14.1 (`BLACKVAULT-V1.1-SPEC.md:288`) y RF-36 (`:199`), `src/blackvault/errors/exceptions.py:92`.

**Evidencia reproducida** (se cambia solo el `uint64` del contador en el offset 34 de la cabecera, campo cubierto por `H_stream` como AAD):

```
original               -> OK
nonce-counter-tampered -> UnsupportedFormatError : Formato o cota no soportada...
```

La manipulación de un campo autenticado produce el mensaje **operativo** de formato/cota en lugar del mensaje uniforme de autenticidad. Cualquiera puede distinguir «nonce manipulado» de «ciphertext manipulado» sin la clave, rompiendo la indistinguibilidad exigida a la clase de autenticidad. No filtra secretos ni permite falsificar tags, por eso es MEDIO y no ALTO.

**Recomendación (no aplicada):** eliminar esa comprobación temprana sobre un campo autenticado, o convertirla en `AuthenticationError`; reservar `UnsupportedFormatError` exclusivamente para campos estructurales/cota no cubiertos por el AAD. Añadir un caso a `test_all_authenticity_failures_share_one_message` que manipule el nonce.

### H-4 — MEDIO — Invocación de `core/streaming.py` desde el servicio mientras subsisten las condiciones bloqueantes

**Citas:** `src/blackvault/services/folder_service.py:80,94` (llamadas directas a `core.streaming.encrypt_stream` / `decrypt_stream`), dictamen `docs/reviews/V11-SEC-DESIGN-DECISION.md:32,165` y spec `BLACKVAULT-V1.1-SPEC.md:47,305` («sin invocación desde CLI, servicio ni prueba»), CA-V11-11 en spec `:378`.

La barrera es real y `STREAMING_APPROVED=False` impide la ejecución criptográfica, por lo que **no hay streaming activo**. Pero la invocación existe y, además, `encrypt_folder` enumera y lee **todos** los archivos de origen (`folder_service.py:56-74`) antes de que la barrera se dispare en `streaming.py:75`: en el producto bloqueado se hace E/S y hashing de todo el árbol para terminar rechazando. Es una desviación de gobernanza/CA-V11-11 y un coste innecesario.

**Recomendación (no aplicada):** comprobar la aprobación en la frontera del servicio (antes de `walk_folder`) o documentar formalmente que «invocar con barrera» se acepta como no-activación; en cualquier caso, no leer fuentes cuando la operación va a ser rechazada.

### H-5 — BAJO — La comprobación de espacio falla abierta

**Cita:** `src/blackvault/services/folder_service.py:39-46`: si `shutil.disk_usage` lanza `OSError`, la función hace `return` y la operación continúa sin la verificación de `≈2× el volumen + margen` exigida por RNF-15/P-34.

**Recomendación (no aplicada):** fallar cerrado con `UnsupportedFormatError` (o un error de estado explícito) cuando no pueda determinarse el espacio libre.

### H-6 — BAJO — Mensaje de formato con extensión v1 en contenedores v2

**Cita:** `src/blackvault/errors/exceptions.py:71-72`: `InvalidFormatError.default_message = "El archivo no tiene un formato .enc válido."`. En la ruta v1 (`format.py:64-88`) este mensaje aparece también para un `.bvault` con `magic`/`suite`/`nonce_len` inválidos.

**Recomendación (no aplicada):** usar un texto neutro («formato de archivo cifrado no válido») congruente con la tabla §14.1.

### H-7 — BAJO — Ventana de truncado no atómico en el archivo de estado del contador

**Cita:** `src/blackvault/core/nonce.py:152-155`: `os.open(..., O_TRUNC)` y `os.write` son dos pasos. Un crash entre ambos deja el estado vacío; la siguiente reserva falla con `NonceReservationError` (`nonce.py:138-140`).

La dirección del fallo es **segura**: nunca se reutiliza un contador ni se emite un nonce, y el estado se recupera manualmente. No es una vulnerabilidad de nonce, sino una disponibilidad.

**Recomendación (no aplicada):** escribir el nuevo valor en un archivo temporal, `fsync` y `os.replace` atómico, con `fsync` de directorio, para eliminar la ventana.

---

## 4. Puntos fuertes

1. **Fidelidad al dictamen:** las cinco fijaciones (SF-1..SF-5) están implementadas literalmente y con trazabilidad en comentarios; no aparece la XOR prohibida ni el literal 69.
2. **Contador global bien resuelto:** estado persistente por `key_id`, bloqueo no bloqueante con fail-fast, quema de rango ante crash y contabilización explícita del commit (`count + 1`).
3. **AAD desde bytes leídos:** `Header.raw` se conserva y se usa tanto en chunks como en `M_commit`; no hay re-serialización de campos interpretados.
4. **Fail-closed:** barrera invocada antes de cualquier lógica en `encrypt_stream`/`decrypt_stream`, valor por defecto `False`, pruebas que solo conmutan en memoria y adaptadores CLI sin acceso a criptografía.
5. **Verificación antes de salida:** todos los tags y el commit se validan antes de `join`; archivo vacío con `N=1` y tag verificado; mensaje de autenticidad único y comprobado por test.
6. **Carpeta B1 coherente:** manifiesto cifrado en el flujo, `metadata_len=0`, rutas re-validadas aunque estén autenticadas, instantánea con `re-stat`, `AtomicTreeWriter` con destino inexistente y limpieza.
7. **Separación de capas y logging:** allowlist de eventos/campos, redacción de valores sensibles, sin claves ni nonces en logs (verificado con valores sembrados).
8. **Evidencia honesta:** el acta F3 declara explícitamente qué no se ejecutó (1.3 GB, RSS, crash real); el recuento de pruebas coincide con la ejecución independiente.

---

## 5. Conclusión sobre C-06

C-06 exige revisión de código de **parseo canónico, AAD desde bytes leídos, máscara de `flags`, ausencia de re-salida antes de verificar y errores uniformes** (`V11-SEC-DESIGN-DECISION.md:145`).

Desde la perspectiva de este Code Review, **los cinco controles enumerados están satisfechos en el núcleo**: `parse_header_v2`/`validate_header_v2` (`format.py:178-230`), `header.raw` como AAD (`streaming.py:104-107,154-157`), comparación estricta de `flags` (`format.py:188-189`), verificación de todos los tags y del commit antes del `return` (`streaming.py:152-170`) y unicidad del mensaje de autenticidad (`exceptions.py:81-84`; `tests/unit/test_v11_streaming.py:175-195`).

**No obstante, C-06 no debe darse por cerrada sin resolver H-1 y H-3**, que afectan a la misma frontera de verificación y de clasificación de errores: la ruta v2 de verificación no verifica y un campo autenticado produce un mensaje de formato. El cierre formal compete a Seguridad (dictamen `:145`, `:160`), no a esta acta; el revisor registra su dictamen técnico como **satisfacción parcial con dos objeciones**.

---

## 6. Declaración final

No se han modificado fuentes, tests, spec, `DECISIONS.md` ni actas de revisión. No se ha cifrado el directorio real de fotos. No se ha activado la barrera en el producto. Se ejecutó `pytest -q` (registro real en §2.9) y tres sondas en memoria/scratch fuera del repositorio para confirmar H-1, H-3 y H-2. Las recomendaciones de la §3 **no han sido aplicadas**.

**Veredicto: APROBADO CON CONDICIONES.** Condiciones para pasar a APROBADO: resolver H-1 y H-2; atender H-3 antes de cerrar C-06; H-4 requiere decisión de gobernanza; H-5..H-7 son mejoras de robustez. Sin perjuicio de lo anterior, la puerta F1-05 y el cierre de condiciones de Seguridad siguen siendo competencia del CO y de Seguridad respectivamente.
