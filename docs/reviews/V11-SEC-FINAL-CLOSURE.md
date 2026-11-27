# BLACKVAULT v1.1 — Cierre final de Seguridad y dictamen sobre la activación de streaming

- **Documento:** `docs/reviews/V11-SEC-FINAL-CLOSURE.md`
- **Rol:** Cybersecurity Engineer — Departamento de Ingeniería (Hermes).
- **Fecha:** 2026-11-27 (CST, UTC-06:00).
- **Régimen:** **SOLO LECTURA.** No se ha modificado código, spec, actas previas, `DECISIONS.md`, barrera ni decisiones. Único archivo escrito en el repositorio: **el presente acta**. Se ejecutaron comandos de verificación de solo lectura (`grep`, `git diff/show`, `--version`, `pytest -q`) sin editar fuentes; la barrera NO se ha conmutado en disco ni en memoria.
- **Objeto:** decidir si las condiciones abiertas del dictamen `V11-SEC-DESIGN-DECISION.md` quedan CERRADAS con la evidencia real disponible y si puede activarse `settings.STREAMING_APPROVED` para liberar `[10]/[11]`.

**Documentos leídos íntegramente, sin modificar:** `docs/reviews/V11-SEC-DESIGN-DECISION.md`, `docs/reviews/V11-QA-REVERIFY.md`, `docs/reviews/V11-CODE-REVERIFY.md`, `docs/evidence/V11-F2-VERIFICATION.md`, `docs/evidence/V11-F3-TESTS.md` (§7), `DECISIONS.md` (puntos 9-11 y v1.1-2..8), `docs/SECURITY-LIMITATIONS.md`, `PROJECT_STATUS.md`, `TASK_BOARD.md`, `BLOCKERS.md`.
**Código leído:** `config/settings.py`, `core/{streaming,nonce,kdf,aead}.py`, `integrity/{format,verifier}.py`, `errors/exceptions.py`, `services/{verification_service,folder_service}.py`, `cli/menu.py` y los tests `test_v11_core.py`, `test_v11_streaming.py`, `test_v11_streaming_memory.py`, `test_v11_folder.py`.

**Convenciones:** `[OBSERVADO]` = cita literal o ejecución real. `[DICTAMEN]` = decisión de Seguridad emitida aquí. `[RESIDUAL]` = observación no bloqueante.

---

## 1. Veredicto y decisión operativa

### 1.1 Veredicto

> ## **CONDICIONES CERRADAS CON OBSERVACIONES**

Los cinco hallazgos abiertos (F-03, F-04, F-05, F-07, F-12) y las siete condiciones abiertas (C-01, C-03, C-04, C-05, C-06, C-07, C-08) del dictamen de diseño **disponen hoy de evidencia real, ejecutada y revisada de forma independiente**. No queda ninguna condición ABIERTA por falta de evidencia. Se cierran todas, con observaciones documentadas en §5 que no son bloqueantes y no requieren reabrir el dictamen.

La duda de *evidencia* que mantenía la barra en `V11-SEC-DESIGN-DECISION.md` §1.1 ha desaparecido: existe batería adversarial ejecutada (referencia 9/9 y producto 113/2), biblioteca verificada con versión fijada (cryptography 46.0.7), cotas medidas con datos reales (1,3 GiB, RSS plano, espacio ≈2×), código revisado por QA (13/13) y por Code Review (APROBADO), y confirmación documentada de indistinguibilidad de errores. La duda de *diseño* ya estaba disipada. No existe fallo criptográfico demostrado ni vulnerabilidad crítica o alta sin resolver.

### 1.2 Decisión sobre la barrera

> ## **ACTIVACIÓN DE STREAMING AUTORIZADA**

`[DICTAMEN]` Seguridad **autoriza** activar `settings.STREAMING_APPROVED = True` para liberar las opciones `[10] Encrypt Folder` y `[11] Decrypt Folder`, porque se satisfacen simultáneamente las tres puertas:
1. **Evidencia técnica**: todas las condiciones F y C cerradas con comandos reales (§2, §3).
2. **Revisiones independientes**: QA **APROBADO 13/13** (`V11-QA-REVERIFY.md` §5) y Code Review **APROBADO** (`V11-CODE-REVERIFY.md` §1).
3. **Gobernanza**: decisiones v1.1-2..8 registradas (`DECISIONS.md:36-43`) y **puerta F1-05 concedida por el CO** el 2026-11-27 (`DECISIONS.md:9`, `PROJECT_STATUS.md:16`, `TASK_BOARD.md:9`, `BLOCKERS.md:10`).

**Este acta NO activa la barrera.** Régimen de solo lectura: el vuelco efectivo a `True` es un cambio de código que compete al PM, y debe ejecutarse con las acciones de §6 (convertir los 2 SKIP en pruebas activas, reverificar [10]/[11] con barrera alta). En el árbol auditado la barrera sigue **False** (`settings.py:22`; `git diff HEAD` confirma que no se ha tocado respecto de `e750792`), con `require_approval()` intacto en las cuatro operaciones (`streaming.py:42-44,161,183,256,274`).

**Fuera de esta autorización:** la publicación en GitHub sigue exigiendo autorización expresa adicional del CO (decisión v1.1-7, `DECISIONS.md:42`), y la entrega Windows mantiene la limitación de permisos documentada (`DECISIONS.md:51`).

---

## 2. Verificación específica de los nueve puntos encargados

### 2.1 F-04 / C-01 — contador global, presupuesto 2^32, reserva atómica crash-safe

`[OBSERVADO]` **Contador global por clave**: `nonce.py:113` deriva el nombre del archivo de estado de `sha256(key_id)[:32]`, de modo que el contador es monótono y distinto por clave; `build_nonce` (`:64-73`) emite `R(4) || uint64_be(contador)` = 12 bytes; `settings.py:29-30` fija 4+8 bytes. `streaming.py:10` y `:107` documentan e implementan el contador global y la reserva de `count + 1` (la invocación del commit se contabiliza).

`[OBSERVADO]` **Presupuesto 2^32**: `settings.py:31` `GCM_INVOCATION_BUDGET = 2 ** 32`; `nonce.py:145-149` calcula `limit = budget - margin` y rechaza antes de emitir cualquier nonce si `current + count > limit`. Rotación anticipada con margen (`:105`).

`[OBSERVADO]` **Reserva atómica crash-safe**: `nonce.py:156-172` usa `mkstemp` en el mismo directorio, `fchmod 0600`, `write + flush + os.fsync`, `os.replace` atómico, limpieza del temporal en fallo y `_fsync_dir` (`:32-43`). Quema de rangos: `:151-153` persiste el nuevo valor **antes** de emitir nonces; si el proceso muere, el rango se consume y nunca se reutiliza. Fail-fast concurrente: `:127-129` `fcntl.flock(LOCK_EX | LOCK_NB)` → `NonceReservationError` (`:106-109` de `exceptions.py`).

`[OBSERVADO]` **Evidencia de tests**: `test_v11_core.py` contiene `test_nonce_counter_is_global_never_reset_per_operation` (`:117`), `test_nonce_counter_is_namespaced_per_key` (`:130`), `test_budget_exhaustion_rotates_before_limit` (`:137`), `test_concurrent_reservers_fail_fast` (`:144`), `test_nonce_state_is_persisted_atomically` (`:202`); `test_v11_streaming.py` añade `test_gcm_budget_exhaustion_is_rejected_before_encrypting` (`:144`) y `test_commit_invocation_is_counted_in_budget` (`:151`). QA R-09 instrumentó `os.open`/`os.replace`: `starts: [0,3]`, `peek: 5`, dos pares `replace`, **cero** eventos `O_TRUNC_STATE` (`V11-QA-REVERIFY.md:44`). La batería de referencia C1-NONCE emitió 111 nonces, 111 únicos (`V11-F2-VERIFICATION.md:97`).

`[DICTAMEN]` **CERRADA.** La mecánica no solo está escrita: está instrumentada y probada en código y en ejecución real.

### 2.2 F-03 / C-04 — batería de referencia + revalidación de producto

`[OBSERVADO]` Batería de referencia desechable, **fuera del producto**, 9/9 PASS (C1-NONCE … C9-BUDGET) en `V11-F2-VERIFICATION.md:93-118`, sin `import blackvault` ni activación de `core/streaming.py` (`:70-86`). Revalidación de producto en Fase 4: `test_v11_streaming.py` ejecuta manipulación de chunk, truncado, reordenamiento, duplicación, commit inválido/reutilizado, bytes añadidos y archivo vacío; `V11-F3-TESTS.md:113-126` registra **113 passed, 2 skipped**, y `V11-QA-REVERIFY.md:35` (R-01) reproduce **113 passed, 2 skipped**, con **13/13 PASS** en total (`:49`). Otra ejecución real de este auditor: `113 passed, 2 skipped in 6.21s`, exit 0. Code Review: **APROBADO**, sin hallazgos bloqueantes (`V11-CODE-REVERIFY.md:17-21`).

`[DICTAMEN]` **CERRADA.** Se cumple exactamente la secuenciación que el dictamen §3.5 exigía: acta de referencia de Fase 2 **más** revalidación de producto con acta de QA. La batería de referencia por sí sola no bastaba; la revalidación existe y basta.

### 2.3 F-05 / C-03 — cotas con datos reales, espacio ~2×, RSS no lineal

`[OBSERVADO]` Datos reales leídos en `V11-F2-VERIFICATION.md:145-176`: volumen 1,3 G / 708 archivos / 0 enlaces; libre ≈11,38 GiB; 2× volumen = 2,52 GiB con ~8,86 GiB de margen (D-01/D-02/D-03 PASS). RSS: `V11-F3-TESTS.md:133` **16 MiB = 37,3 MiB, 64 MiB = 37,3 MiB** (delta −0,0 al cuadruplicar); QA R-10 confirma 37,1/37,2 y R-11 mide **1,3 GiB sintético con contenedor `.bvault` completo a 45,5 MiB de pico**, por debajo del umbral de 68 MiB, con hashes original/recuperado idénticos (`V11-QA-REVERIFY.md:44-46`). Fallo cerrado de espacio verificado: R-07, `disk_usage` con `OSError` → `UnsupportedFormatError` sin destino (`:41`; `folder_service.py:55-66`). Cota de RNF-14 en `settings.py:32-40` (chunk 1 MiB, MAX 64 MiB, MAX_ENTRIES 100000, ruta 4096, `STREAM_MAX_FILE_SIZE` 2 GiB configurable). Decisión v1.1-8 registrada en `DECISIONS.md:43`.

`[DICTAMEN]` **CERRADA**, con la salvedad honesta de QA: no se simuló un disco físicamente lleno (P-34 en sentido estricto) ni un crash real de SO (P-38); se verifica la misma rama de código por inyección de `OSError` y por traza de `os.replace`. Se registran como `[RESIDUAL]` en §5, no como bloqueo.

### 2.4 F-07 — archivo vacío N=1 sin retorno anticipado

`[OBSERVADO]` `_materialize_chunks` produce `[b""]` para entrada vacía (`streaming.py:57,63-64`); `count = len(chunks) >= 1` (`:164`); `_encrypt_into` rechaza cuerpo vacío salvo que `count == 1` (`:122`); `validate_header_v2` espera exactamente 1 chunk cuando `plaintext_len == 0` (`format.py:206-210`). `_authenticate_stream` (`:222-245`) **no tiene retorno anticipado**: agota el iterador, verifica todos los tags y afterwards el `commit_tag`. Prueba dedicada: `test_empty_file_has_one_verified_chunk_without_early_return` (`test_v11_streaming.py:120`) y `test_chunk_count_must_match_ceil_and_empty_file_uses_one` (`test_v11_core.py:94`). Referencia C7-EMPTY PASS (`V11-F2-VERIFICATION.md:108-109`): tag modificado y byte añadido tras el commit → rechazo uniforme.

`[DICTAMEN]` **CERRADA.** Existe evidencia de producto, no solo del modelo.

### 2.5 F-12 / C-05 — cryptography 46.0.7 y HKDF-Expand

`[OBSERVADO]` `V11-F2-VERIFICATION.md:9,21-45`: `cryptography 46.0.7` (también por `importlib.metadata`), Python 3.14.9, macOS 15.8.2; `HKDFExpand` importable, deriva 32 bytes, `info` distinto produce clave distinta (V-01/V-02 PASS). AES-256-GCM: ida/vuelta exacta, `InvalidTag` al manipular ciphertext y AAD (V-03..V-05 PASS, `:52-61`). Ejecución de este auditor: `cryptography 46.0.7`, `pytest 8.4.2`. Uso real en `kdf.py:40-44`: `HKDFExpand(algorithm=SHA256, length=32, info="BLACKVAULT/COMMIT/v1"||key_id||H_stream).derive(clave_maestra)` — PRK es la clave maestra, `key_id` solo contexto público (`:25-30`), conforme a §2.3 del dictamen.

`[DICTAMEN]` **CERRADA.** Circunscrita al entorno verificado, que es precisamente el entorno de producto.

### 2.6 C-06 — verificación [06], AAD, flags y errores uniformes

`[OBSERVADO]` **[06] autentica de verdad**: `verifier.py:45` invoca `core.streaming.authenticate_stream_bytes`, que valida todas las etiquetas (`streaming.py:239-243`) y el `commit_tag` (`:244`) con `sink=None` (`:301`); `valid=True` solo tras verificar (`:46`). QA R-02/R-03: ciphertext y commit manipulados → `AuthenticationError`, antes `valid=True` (`V11-QA-REVERIFY.md:36-37`). **AAD desde bytes leídos**: `header.raw` se conserva byte a byte (`format.py:143,217`) y se usa tal cual en `AAD_i` (`streaming.py:129-132`) y en `M_commit` (`:141-143`); `build_header_v2` (`:159-175`) es la única serialización canónica y `HEADER_LEN_V2` se deriva (`:117-118` = 78). **flags estrictos**: `validate_header_v2:188-189` exige `flags == FLAGS_STREAM` (0x00, `settings.py:28`); en v1, `format.py:77-80` da mensaje propio solo a 0x01. **Errores uniformes tras H-3**: se eliminó la comprobación temprana del contador (`streaming.py:234-236`); `_open_chunk` y `_verify_commit` convierten `InvalidFormatError` en `AuthenticationError` (`:195-201,209-219`); mensaje único en `exceptions.py:84-87`, con `TruncatedFileError` como alias (`:129`). Prueba: `test_all_authenticity_failures_share_one_message` (`test_v11_streaming.py:175-201`); QA R-05 confirma convergencia. Code Review §5: «C-06 queda técnicamente satisfecha y sin objeciones pendientes».

`[DICTAMEN]` **CERRADA**, con reconocimiento explícito del residual R-3 (`authenticate_stream_bytes` no invoca la barrera por ser operación de solo lectura; decisión documentada en `streaming.py:288-301` y `V11-F3-TESTS.md:156`).

### 2.7 C-07 — decisiones registradas y puerta F1-05

`[OBSERVADO]` **Decisiones**: `DECISIONS.md:36-43` contiene la sección «Decisiones v1.1-2..8 registradas (Nivel 2, PM con revisión CTO)» con los ocho puntos; puntos 9-11 del CO en `:32-34`. **Limitación documentada**: `SECURITY-LIMITATIONS.md:37-50`, `README.md`, `BLOCKERS.md`. **F1-05 concedida por el CO**: `DECISIONS.md:9` registra «APROBACIÓN CONCEDIDA (sesión 2026-11-27): «tienes la autorización para la realización de los puntos»», interpretada como autorización para ejecutar el plan del PM; `PROJECT_STATUS.md:16` «PUERTA F1-05 — APROBADA POR EL CO»; `TASK_BOARD.md:9` F1-05 `terminado_aprobado`; `BLOCKERS.md:10` «APROBADA por el CO el 2026-11-27 … Ya no bloquea». El punto 9 del CO (`DECISIONS.md:32`) eligió explícitamente el incremento v1.1 (streaming + carpetas) para cifrar los 708 archivos.

`[DICTAMEN]` **CERRADA.** Se constata una inconsistencia documental: actas escritas bajo una postura conservadora (`V11-SEC-DESIGN-DECISION.md:146`, `V11-QA-REVERIFY.md:79`, `V11-F3-TESTS.md:83`) afirmaban «F1-05 no concedida» porque la evidencia aún estaba incompleta. La concesión del CO, en cambio, está registrada desde `DECISIONS.md:9` y es confirmada por tres documentos de estado. Agotada la evidencia en este acta, la interpretación conservadora queda sin objeto y C-07 se cierra. La concesión autoriza la activación del producto; **no** autoriza publicación (v1.1-7).

### 2.8 C-08 — indistinguibilidad de errores de autenticidad

`[OBSERVADO]` QA R-05 (contador del nonce manipulado), R-02 (ciphertext) y R-03 (commit) convergen en el **mismo** `AuthenticationError`, nunca en `UnsupportedFormatError` (`V11-QA-REVERIFY.md:36-39,68`); R-07 separa la clase formato/cota (mensaje operativo distinto) y R-13 confirma que clave, nonce y `commit_tag` sembrados no aparecen en logs (`:41,47`). Code Review H-6: `InvalidFormatError.default_message` neutral (`exceptions.py:73-75`); `TruncatedFileError` es alias, no error distinguishable. `StreamingNotApprovedError` (`exceptions.py:34-40`) pertenece a la clase «estado del producto», no a autenticidad, y QA R-08/QA-04 lo confirma. Batería: `test_all_authenticity_failures_share_one_message`.

`[DICTAMEN]` **CERRADA.** La confirmación documentada que el dictamen §3.7/§5 exigía existe en QA y Code Review, y el mensaje propio de `StreamingNotApprovedError` quedó reconciliado como estado de aprobación, no como oráculo de autenticidad.

### 2.9 Barrera en el árbol actual

`[OBSERVADO]` `settings.py:22` `STREAMING_APPROVED = False`; `git diff HEAD -- settings.py` muestra el cambio de `VERSION` a 1.1.0 pero **no** cambios en la barrera; `git show HEAD:...settings.py` también la tiene en `False`. `require_approval()` en `streaming.py:42-44` y sus cuatro llamadas (`:161,183,256,274`) están intactas. Los 2 SKIP siguen con motivo «pendiente de aprobación de Seguridad» (`test_streaming.py:11,16`).

`[DICTAMEN]` El árbol está **en el estado de seguridad correcto** para el cierre. La barrera debe conmutarse a `True` **solo** mediante el cambio de código controlado descrito en §6, nunca por este acta ni por conmutación en memoria.

---

## 3. Tabla de cierre formal

| ID | Estado | Evidencia citada |
|---|---|---|
| **F-03** | **CERRADA** | Batería referencia 9/9 (`V11-F2-VERIFICATION.md:93-118`) + revalidación producto 113/2 (`V11-F3-TESTS.md:113-126`; QA R-01 `V11-QA-REVERIFY.md:35`, 13/13 en `:49`) + Code Review APROBADO (`V11-CODE-REVERIFY.md:17`). §2.2 |
| **F-04** | **CERRADA** | `settings.py:31` (2^32); `nonce.py:113,145-149,156-172,127-129` (global, rotación, fsync+replace, burn, fail-fast); 6 tests dedicados en `test_v11_core.py:117-202` + QA R-09 (`:44`). §2.1 |
| **F-05** | **CERRADA** (obs.) | `V11-F2-VERIFICATION.md:145-176` (1,3 G/708 archivos, 2× cabe); `V11-F3-TESTS.md:133` (37,3/37,3 MiB); QA R-10/R-11 (`:44-46`, 1,3 GiB → 45,5 MiB < 68 MiB, hashes idénticos); v1.1-8 en `DECISIONS.md:43`. Salvedad P-34/P-38 en §5. §2.3 |
| **F-07** | **CERRADA** | `streaming.py:57,164,122,222-245` (N=1, sin retorno anticipado); `test_v11_streaming.py:120`; `test_v11_core.py:94`; referencia C7-EMPTY (`V11-F2-VERIFICATION.md:108-109`). §2.4 |
| **F-12** | **CERRADA** | `cryptography 46.0.7` verificado (`V11-F2-VERIFICATION.md:9,21-45`, V-01..V-05 PASS); HKDF-Expand real en `kdf.py:40-44`; ejecución de este auditor: 46.0.7. §2.5 |
| **C-01** | **CERRADA** | Misma evidencia que F-04; QA R-09 traza real de dos `os.replace`, cero `O_TRUNC`, `starts [0,3]`, `peek 5` (`V11-QA-REVERIFY.md:44,66`). §2.1 |
| **C-03** | **CERRADA** (obs.) | QA R-10/R-11 y R-07 (`V11-QA-REVERIFY.md:41,44-46,67`); cotas en `settings.py:32-40` y `folder_service.py:55-66`; D-01..D-03 (`V11-F2-VERIFICATION.md:174-176`). Salvedad P-34/P-38 en §5. §2.3 |
| **C-04** | **CERRADA** | Misma evidencia que F-03; batería adversarial de producto ejecutada y QA 13/13; Code Review sin objeciones. Salvedad P-34/P-38 en §5. §2.2 |
| **C-05** | **CERRADA** | Misma evidencia que F-12: venv con versión fijada, primitivas HKDF-Expand y AES-256-GCM, comando/salida/SO registrados (`V11-F2-VERIFICATION.md:196-200`). §2.5 |
| **C-06** | **CERRADA** (obs.) | `verifier.py:45-46`; `streaming.py:239-245,129-143,234-236,195-219`; `format.py:117-118,143,188-189,206-210`; `exceptions.py:84-87,129`; Code Review §5 «técnicamente satisfecha». Residual R-3 reconocido. §2.6 |
| **C-07** | **CERRADA** | v1.1-2..8 en `DECISIONS.md:36-43`; puntos 9-11 en `:32-34`; limitación en `SECURITY-LIMITATIONS.md:37-50`; F1-05 concedida en `DECISIONS.md:9`, `PROJECT_STATUS.md:16`, `TASK_BOARD.md:9`, `BLOCKERS.md:10`. §2.7 |
| **C-08** | **CERRADA** | QA R-02/R-03/R-05/R-07/R-13 (`V11-QA-REVERIFY.md:36-41,47,68-69`); Code Review H-6; `exceptions.py:34-40,73-75,84-87,129`; `test_all_authenticity_failures_share_one_message`. §2.8 |

**Resumen:** 5/5 hallazgos CERRADOS · 8/8 condiciones CERRADAS (C-01, C-03, C-04, C-05, C-06, C-07, C-08; C-02 ya cerrada en diseño). **0 ABIERtas.** Veredicto: **CERRADAS CON OBSERVACIONES**.

---

## 4. Criterios de calidad verificados en este cierre

- No existe fallo criptográfico demostrado: nonce publicado (32+64 bits), commit con dominio separado desde la clave maestra, AAD desde bytes leídos, semántica honesta del registro de cierre (no *key commitment*).
- Batería real: `113 passed, 2 skipped`, exit 0, reproducida por tres actores distintos (Backend, QA, Code Review) y por este auditor.
- Sin secretos en logs: QA R-13 y `test_seeded_nonce_and_commit_tag_never_appear_in_logs`.
- Arquitectura preservada: 0 imports de `core/` o `cryptography` en los 18 archivos de CLI (auditoría `grep` de este auditor, `menu.py:5-16` importa servicios).
- Barrera intacta y conmutada solo en memoria por los audits previos; en disco, `False`.

---

## 5. Riesgos residuales (no bloqueantes)

1. **`[RESIDUAL]` P-34 — disco físicamente lleno.** No se agotó un disco real; se verificó la rama equivalente por `OSError` inyectado (R-07) y el código de insuficiencia (`folder_service.py:65-66`). Riesgo: bajo; la lógica es fail-closed y no crea destino.
2. **`[RESIDUAL]` P-38 — crash real de SO durante la promoción.** No se produjo un crash de proceso; la atomicidad se verificó por lectura de código (`nonce.py:156-172`, `tree_write.py`) y por la traza real de `os.replace` de QA R-09. Riesgo: bajo, acotado por `mkstemp` + `fsync` + `os.replace` + `fsync` de directorio.
3. **`[RESIDUAL]` R-1 — [06] materializa el contenedor en RAM.** `VerificationService.verify_file` usa `read_bounded(limit=2 * STREAM_MAX_FILE_SIZE)` = 4 GiB por defecto (`verification_service.py:19`; `io_stream.py:15`) y `streaming.py:301` `io.BytesIO(bytes(blob))`. Verificar un `.bvault` de 1,3 GiB exige ~1,3 GiB de RAM. Está fuera del alcance citado de H-2 (que cubría `core/streaming.py` y `folder_service.py`) y no invalida H-1, pero es la misma familia RNF-14 en la frontera [06]. **No bloquea la activación** porque [06] no activa streaming y el contenido cifrado real aún no se ha verificado con esta herramienta.
4. **`[RESIDUAL]` R-2 — test de H-7 comprueba postcondiciones.** `test_nonce_state_is_persisted_atomically` verifica valor y ausencia de temporales, pero no intercepta `os.fsync`/`os.replace`. Mitigado por la instrumentación independiente de QA R-09.
5. **`[RESIDUAL]` R-3 — `authenticate_stream_bytes` no invoca la barrera.** Operación de solo lectura, sin entrega de plaintext; decisión documentada (`streaming.py:288-301`), reconocida por Code Review y por este acta.
6. **`[RESIDUAL]` Limitación Windows de permisos.** `os.chmod` no fija ACL de solo propietario; primera entrega es macOS (`DECISIONS.md:51`). Reevaluar en entrega multiplataforma.
7. **`[RESIDUAL]` Inconsistencia documental de F1-05.** Varias actas siguen escribiendo «F1-05 no concedida» con base en la postura conservadora previa a la evidencia. Se resuelve aquí; conviene que PM/CO armonicen esos textos en la próxima actualización de estado.

---

## 6. Recomendaciones

1. **PM — activación controlada:** conmutar `STREAMING_APPROVED` a `True` en `settings.py:22` como cambio de código registrado, con revisión CTO y actualización de `CHANGELOG.md`/`README.md`/`SECURITY-LIMITATIONS.md`.
2. **PM/QA — cerrar los 2 SKIP:** una vez concedida la aprobación (F1-05 y este dictamen), convertir `test_streaming.py:11,16` de SKIP a pruebas activas y reverificar el mensaje de `StreamingNotApprovedError` en el estado nuevo.
3. **QA — verificar [10]/[11] con barrera alta:** ejecutar ida/vuelta real sobre un directorio sintético equivalente a 708 archivos con la barrera en `True`, y ejecutar P-34 (disco lleno) y P-38 (crash determinista vía hook) para agotar los dos residuales; esto convertiría «CERRADAS CON OBSERVACIONES» en «CERRADAS» sin reservas.
4. **CTO — atender R-1:** valorar `authenticate_stream_file` con `StreamBodyReader` sobre el archivo, o documentar [06] como operación no streaming. No es bloqueante para la activación.
5. **Gobernanza — armonizar documentación** de F1-05 y actualizar `TASK_BOARD.md`/`PROJECT_STATUS.md` con el cierre de condiciones de este acta.
6. **CO — mantener separada la publicación:** ninguna subida a GitHub sin autorización expresa (v1.1-7); ninguna ejecución sobre el directorio real de fotos sin la verificación de §6.3.

---

## 7. Declaración final

Se declara que **no** se ha modificado código, spec, actas previas, `DECISIONS.md`, barrera ni decisiones. No se ha activado `STREAMING_APPROVED` en disco ni en memoria. No se ha cifrado el directorio real de fotos. No se hizo commit, push ni publicación. Los comandos ejecutados son de solo lectura o de verificación funcional autorizada y no alteraron fuentes. Único archivo escrito: el presente acta.

**Veredicto: CONDICIONES CERRADAS CON OBSERVACIONES.**
**Decisión: ACTIVACIÓN DE STREAMING AUTORIZADA** (por Seguridad, supeditada a la ejecución del cambio de código de §6 y a la autorización expresa del CO para cualquier publicación).
