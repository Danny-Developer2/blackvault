# BLACKVAULT v1.1 — Revisión de arquitectura (CTO / Software Architect)

**Documento:** `docs/reviews/V11-CTO-ARCHITECTURE.md`
**Autor:** CTO / Software Architect — Departamento de Ingeniería (Hermes)
**Fecha:** 2026-11-27
**Fase:** Fase 1 del incremento v1.1 — revisión técnica de la spec, previa a Seguridad.
**Régimen:** **SOLO LECTURA.** No se ha programado, instalado ni modificado código, spec ni actas. Único archivo escrito: el presente acta. No se han ejecutado pruebas criptográficas, de integridad ni de rendimiento.
**Encargo:** validar la viabilidad técnica del streaming autenticado y del soporte de carpetas, y revisar que las propuestas de cierre de F-01..F-12 y C-01..C-08 sean técnicamente *sound* antes de remitirlas a Seguridad.

## 0. Documentos leídos y evidencia de disco

Leídos íntegramente, sin modificarlos:

| Documento | Uso en esta revisión |
|---|---|
| `docs/spec/BLACKVAULT-V1.1-SPEC.md` (503 líneas) | Fuente de requisitos RF-24..RF-36, RNF-14..RNF-19, §10, §12, §18, Anexos A/B/C y decisiones v1.1-1..8. |
| `docs/design/F2-STREAMING-FORMAT.md` (360 líneas) | Diseño de partida: cabecera de 57/69 bytes, derivación XOR, commitment, cotas, contratos de capas (§2, §3, §6.1, §7). |
| `docs/reviews/CTO-ARCHITECTURE.md` (350 líneas) | Arquitectura v1.0 que se conserva (§2 capas, §3 árbol, §6 formato, §8 condiciones C1-C5). |
| `docs/reviews/SEC-FORMAT-REVIEW.md` (167 líneas) | Dictamen **APROBADO CON CONDICIONES**; 12 hallazgos y 8 condiciones (§1.2, §3, §4, §5). |
| `DECISIONS.md` | Punto 9 (cambio de alcance v1.1, §32), umbral 64 MiB (§8, §29, §39), decisión 5 (§26), limitación Windows (§40). |

Verificación adicional en modo solo lectura sobre el árbol real (`find`/`read_file`), porque la viabilidad debe contrastarse con código ejecutado y no solo con documentación:

- `[OBSERVADO]` Existe el árbol v1.0 con **42 archivos Python** bajo `src/blackvault/`. La spec v1.1 afirma «no se ha programado» en el sentido del *incremento*; esa afirmación es correcta para v1.1, pero **no debe leerse como «no hay código»**: hay una implementación v1.0 ya comiteada que condiciona la arquitectura propuesta.
- `[OBSERVADO]` `src/blackvault/core/streaming.py:10-22` implementa una barrera *fail-closed* real: `require_approval()` consulta `settings.STREAMING_APPROVED` y `encrypt_stream`/`decrypt_stream` lanzan `StreamingNotApprovedError`. **El bloqueo de Seguridad está instrumentado en código**, no es solo documental.
- `[OBSERVADO]` `src/blackvault/core/aead.py:9-12` valida `len(nonce) == settings.NONCE_LEN` (12) antes de delegar; `aead.py:23-35` verifica la etiqueta antes de devolver plaintext y traduce `InvalidTag`/`ValueError` a `AuthenticationError` genérico.
- `[OBSERVADO]` `src/blackvault/integrity/format.py:36` guarda `raw` —«bytes exactos: se usan como AAD, no se regeneran»— y `format.py:59-93` valida versión, suite y `flags` con comparación estricta. La regla F-10 ya tiene un precedente implementado en v1.0.
- `[OBSERVADO]` `src/blackvault/files/safe_write.py:14-91` implementa `AtomicWriter`: temporal en el mismo directorio, `fchmod(0600)` antes de escribir, `fsync` + `os.replace`, y limpieza en `__exit__` si no hubo `commit`. Es un escritor de **un solo archivo**, no de árboles.
- `[OBSERVADO]` `docs/reviews/V11-CTO-ARCHITECTURE.md` no existía antes de esta revisión.

Convenciones: `[PROPUESTA CTO]` = juicio de arquitectura de Nivel 2, **no aprobado**, a registrar en `DECISIONS.md` por el PM. `[COMPETE A SEGURIDAD]` = dictamen que este acta **no emite ni adelanta**. `[CANDIDATA A VERIFICAR EN FASE 2]` = tecnología no probada: requiere venv, versión fijada, instalación, prueba mínima ejecutada y registro real. `[HALLAZGO CTO]` = incidencia técnica detectada en la propuesta. `[NO VERIFICADO]` = sin evidencia de ejecución.

> **Todo el contenido técnico siguiente es propuesta sujeta a validación del PM y a dictamen de Seguridad. Ninguna tecnología se declara verificada. Ninguno de los hallazgos F-01..F-12 ni condiciones C-01..C-08 se da por cerrado. Esta revisión no autoriza implementación, no sustituye la puerta F1-05 ni el dictamen de cierre de Seguridad, y no aprueba lo que compite a Seguridad.**

---

## 1. Veredicto técnico

**VIABLE CON CONDICIONES.**

La arquitectura es viable: el streaming autenticado se apoya en primitivas estándar y en un esquema que el propio dictamen de Seguridad califica de «estructuralmente correcto y direccionalmente aceptable» (`SEC-FORMAT-REVIEW.md` §1.1), y el modo carpeta puede reutilizar **una sola** implementación de streaming si el manifiesto viaja como registros dentro del mismo flujo (spec §7.2, opción B1). No existe una falla criptográfica demostrada que invalide el diseño, por lo que **NO VIABLE sería desproporcionado**.

No es **VIABLE** sin reservas porque subsisten, además de los doce hallazgos y ocho condiciones abiertos, tres incidencias técnicas concretas detectadas en esta revisión que deben resolverse **antes** de remitir el formato a Seguridad:

1. `[HALLAZGO CTO-1 — DIMENSIONAL, BLOCKING]` La estructura de nonce recomendada en el Anexo A, F-01 —`R` de 64 bits + contador de 64 bits— produce un IV de **128 bits (16 bytes)**, incompatible con el campo `nonce_len` de 12 bytes de la cabecera (spec §12; `F2-STREAMING-FORMAT.md` §3.1), con `NONCE_LEN = 12` de `core/aead.py:11` y con el propio nonce de 96 bits que GCM espera en este producto. Solo la alternativa citada en la misma fila (prefijo de 32 bits + contador de 64 bits) da 96 bits. **La división de bits es decisión de Seguridad (C-01); este acta no la fija**, pero exige que la spec deje de proponer una longitud inviable como «recomendada».
2. `[HALLAZGO CTO-2 — CONSTANTE, BLOCKING]` La validación temprana propuesta en F-01/Anexo A F-06 usa `header_len == 69 + metadata_len`, valor heredado de `F2-STREAMING-FORMAT.md` §3.1. La cabecera v1.1 de la spec §12 añade `kind` (1 byte) y `entry_count` (8 bytes), lo que da **78 bytes fijos**, no 69. Un `header_len` escrito a mano en dos documentos es una fuente de divergencia; debe derivarse de una única función de serialización canónica y fijarse en Fase 3 con revisión criptográfica.
3. `[HALLAZGO CTO-3 — SECUENCIACIÓN, BLOCKING]` F-03 exige ejecutar la batería P-14..P-35 «antes de cualquier implementación», pero esos casos (spec §19.2/§19.3) son pruebas de cifrado/descifrado **de extremo a extremo** que requieren que `core/streaming.py` exista. La spec §19.4 añade que ningún caso se ejecuta antes de cerrar C-01..C-08. Tal como está redactado, el cierre de C-04 es **no alcanzable** en el orden literal. Compete a PM/QA/Seguridad decidir si la batería de Fase 2 usa una implementación de referencia desechable (fuera del producto, sin activar `core/streaming.py`) o si C-04 se verifica tras Fase 4 con una puerta de re-apertura antes delRelease.

Condiciones generales para viabilidad plena (ninguna satisfecha en esta revisión):

- **Condición A — Dictamen de cierre.** Seguridad documente F-01..F-12 y C-01..C-08 conforme a CA-09 (`SEC-FORMAT-REVIEW.md` §5). Hasta entonces rige `F2-STREAMING-FORMAT.md` §6.1: `core/streaming.py` sin funcionalidad, sin invocación desde CLI, servicio ni prueba; CA-07 y prueba 9 en SKIP (spec §39, §15.2, Anexo B).
- **Condición B — Resolución de CTO-1, CTO-2 y CTO-3** con participación de Seguridad en lo criptográfico y del PM en lo operativo.
- **Condición C — Verificación real de bibliotecas (C1/C-05, F-12)** en Fase 2.
- **Condición D — Decisiones del CO v1.1-1..8** (spec, «Decisiones pendientes del CO») y registro de las decisiones Nivel 2 del CTO/PM en `DECISIONS.md`.
- **Condición E — Puerta F1-05** de aprobación explícita del CO previa a escribir código (`DECISIONS.md` §8; spec §20).

`[SUPUESTO]` Complejidad **alta**, coherente con spec §21: el formato concentra la complejidad criptográfica y el modo carpeta añade recorrido, instantánea, manifiesto y promoción atómica de árbol.

---

## 2. Arquitectura propuesta para los dos modos

### 2.1 Modalidad A — streaming autenticado de un archivo grande

`[PROPUESTA CTO]`: un único pipeline por chunks, **sin duplicar lógica** respecto de la Modalidad B.

```
cli/commands/encrypt.py  (adaptador delgado; sin importar core/)
        |
        v
services/encryption_service.py  (decide ruta, umbral y permiso de sobrescritura)
        |
        v
core/streaming.py  (COORDINADOR; require_approval() intacto; sin E/S directa)
        |        |             |              |
        v        v             v              v
integrity/   core/aead.py  core/nonce.py  core/kdf.py
 format.py   (AESGCM)      (R||contador)  (HKDF commit, si Seguridad lo adopta)
        |
        v
files/io_stream.py  ->  files/safe_write.py (AtomicWriter: temporal + fsync + os.replace)
```

Contratos (coherentes con spec §13 y `F2-STREAMING-FORMAT.md` §7.1-§7.4):

- `core/streaming.py` recibe **manejadores/bloques inyectados**; no conoce rutas, no decide destino y no importa `cli/`, `keys/`, `files/` ni `integrity/`.
- `integrity/format.py` posee la serialización canónica, el `header_len` derivado de la función de serialización (no literal) y el AAD construido desde **bytes leídos** (`Header.raw`, ya existente en `format.py:36`). Extender a `version = 0x0002` sin re-serializar campos interpretados (F-10).
- `core/aead.py` sigue siendo el único contacto con la biblioteca AES-GCM; la etiqueta de 16 bytes la gestiona la librería (`aead.py:15-21`).
- `files/safe_write.py` mantiene `AtomicWriter` para archivo único; la promoción solo ocurre tras verificar todas las etiquetas y el commit (spec §6.1, F2 §5).

### 2.2 Modalidad B — cifrado recursivo de carpetas (contenedor `.bvault`)

`[PROPUESTA CTO — remitida a la decisión v1.1-1 del CO]`: **B1, contenedor único**, por las cinco razones de la spec §7.2 (un solo temporal y renombrado, nombres cifrados, un solo dominio de autenticación, un solo `chunk_count`/commit, sin artefacto de manifiesto suelto). B2 queda como alternativa no adoptada. El nombre `.bvault` es decisión Nivel 2 del CTO (spec §1) y **solo tiene sentido si B1 es aprobada**; no se declara aprobado aquí.

```
cli/commands/encrypt_folder.py / decrypt_folder.py   (opciones [10]/[11], spec §7.3)
        |
        v
services/folder_service.py  (orquesta instantánea, advertencia y politica de aborto)
        |        |
        v        v
files/walk.py  integrity/manifest.py
(snapshot,     (serialización canónica; construye
 canonicaliza-  registros de manifiesto como CHUNKS
 ción, rechazo  autenticados, no como metadatos)
 de no-regulares)
        |        |
        +----> core/streaming.py  <- EL MISMO pipeline de la Modalidad A (kind=0x02)
                        |
                        v
              files/tree_write.py (nuevo; AtomicTreeWriter)
                        |
                        v
         directorio de preparación -> promoción -> verificación -> limpieza
```

Puntos de diseño:

1. **Una sola implementación.** El manifiesto y el contenido de los 708 archivos se emiten como registros encadenados del mismo flujo de chunks (spec §7.2, RF-27). El registro de manifiesto antecede a los registros de contenido; `kind = 0x02` distingue el contenedor sin sobrecargar `flags` (spec §10.3, F-09).
2. **Metadatos vs. manifiesto.** Para mantener `metadata_len = 0` en v1.1 (Anexo A, F-06), el manifiesto **debe** viajar en el flujo de chunks, nunca en el bloque `metadata` de la cabecera. Esto es compatible con la spec §7.2 y lo considero técnicamente sound; debe quedar escrito en el formato de Fase 3 para evitar que un implementador lo reubique.
3. **Instantánea y aborto.** `files/walk.py` captura ruta relativa canónica, tamaño, `mtime_ns` y `(device, inode)`; `services/folder_service.py` hace `re-stat` antes de cada lectura; cualquier desaparición, renombrado, cambio de tamaño, `mtime` o identidad aborta sin salida (spec §7.2, RF-28, CA-V11-09). Los archivos añadidos después de enumerar se excluyen con advertencia previa (spec §14, decisión v1.1-6).
4. **Path traversal.** Rutas relativas, separador `/`, UTF-8 normalizado, sin `.`/`..`, sin raíz ni prefijo de unidad; en restauración se re-validan contra el destino **incluso si el manifiesto está autenticado** (RF-30). Un atacante con la clave podría fabricar un `.bvault` con rutas `../`; la autenticidad del manifiesto no sustituye la validación de destino.
5. `[HALLAZGO CTO-4 — atomicidad, feasibility]` La promoción atómica de un **árbol** no es equivalente a la de un archivo. `AtomicWriter` usa `os.replace()` sobre un archivo; en POSIX, `os.replace()` de un directorio sobre un destino **existente y no vacío** falla. La garantía de la spec §6.1/§7.2 solo es estricta si el destino **no existe** (renombrado de directorio a ruta nueva es atómico). Si el destino existe, hace falta una semántica explícita: rechazar, o mover el destino antiguo a un nombre de respaldo y promover —secuencia de dos pasos **no atómica** ante un crash—. `[PROPUESTA CTO]` exigir destino inexistente para la promoción atómica y tratar la sobrescritura como confirmación explícita con ventana documentada; añadir `fsync` del directorio antes y después del renombrado, y una prueba de crash-consistency. Compete al PM la decisión operativa y a QA su evidencia.
6. **Verificación sin salida.** Las operaciones [06] y [07] reconocen `.bvault` y usan el mismo analizador que el descifrado, descartando contenido (spec §7.3, RF-13, F2 §5.6).

### 2.3 Grafo de dependencias y regla dura

Se conserva el grafo de `CTO-ARCHITECTURE.md` §2: `cli/ → services/ → {keys/, files/, integrity/, config/} → core/`; `errors/` y `logging/` transversales. Regla dura: **la CLI nunca importa criptografía ni `core/`**. El streaming activado no la relaja: `core/streaming.py` permanece puro y `require_approval()` sigue siendo la barrera (evidencia `streaming.py:10-22`). La verificación estática de la regla se registra como evidencia (spec §19.4).

---

## 3. Estructura de directorios y módulos nuevos

`[PROPUESTA CTO]` — **presentar primero lo que ya existe**. El árbol real ya contiene `core/aead.py`, `core/nonce.py`, `core/kdf.py`, `core/streaming.py` (barrera), `files/io_stream.py`, `files/paths.py`, `files/safe_write.py`, `integrity/format.py`, `integrity/verifier.py` y los adaptadores CLI 00-09. Por tanto, el incremento **no crea una fachada cripto nueva**, solo activa, extiende y añade lo siguiente:

```
src/blackvault/
├── core/
│   ├── aead.py          # YA EXISTE: único contacto con AESGCM; no envolver en crypto.py
│   ├── nonce.py         # YA EXISTE: extender con derivación NIST SP 800-38D §8.2.1
│   │                    #  (división de bits COMPETE A SEGURIDAD — C-01; ver CTO-1)
│   ├── kdf.py           # YA EXISTE (Argon2id no habilitado): añadir HKDF-Expand si C-02
│   └── streaming.py     # YA EXISTE como barrera: ACTIVAR solo tras C-01..C-08 + F1-05
├── files/
│   ├── walk.py          # NUEVO: enumeración, canonicalización, instantánea, tipos
│   ├── tree_write.py    # NUEVO (propuesto): AtomicTreeWriter, reutiliza semántica de safe_write
│   ├── io_stream.py     # YA EXISTE: bloques de chunk_size
│   ├── paths.py         # YA EXISTE: reforzar contra traversal en restauración
│   └── safe_write.py    # SIN CAMBIOS en AtomicWriter; evitar mezclar archivo y árbol
├── integrity/
│   ├── format.py        # EXTENDER a v2 (kind, nonce_base/prefix, chunk_size/count, entry_count)
│   ├── manifest.py      # NUEVO: serialización canónica del manifiesto y cotas de entradas
│   └── verifier.py      # EXTENDER a commit + manifiesto, sin entregar contenido a la CLI
├── services/
│   ├── folder_service.py  # NUEVO: orquestación de instantánea, aborto y promoción
│   └── ...                # encryption/decryption/verification/info existentes
├── cli/commands/
│   ├── encrypt_folder.py  # NUEVO: opción [10]
│   ├── decrypt_folder.py  # NUEVO: opción [11]
│   └── verify.py / file_info.py  # EXTENDER para reconocer .bvault (spec §7.3)
└── config/settings.py     # UMBRAL_STREAMING, MAX_*, DEFAULT_CHUNK_SIZE (valores en Fase 3)
```

`[PROPUESTA CTO — decisión Nivel 2 a registrar]` Respecto de «`crypto.py` frente a `aead.py` + `nonce.py`» (spec §10.1/§10.2, `F2-STREAMING-FORMAT.md` §7 nota de correspondencia): **recomiendo conservar `aead.py` + `nonce.py` + `kdf.py` y NO introducir `crypto.py`**, para no duplicar una fachada sobre módulos que ya existen y ya son auditables. Un único contrato lógico (`sell`/`open`/`random_bytes`/`derive_commit_key`, spec §13) puede implementarse como funciones de esos tres módulos. Sujeto a validación del PM y registro en `DECISIONS.md`.

`[PROPUESTA CTO — decisión Nivel 2]` Mantener `files/tree_write.py` separado de `files/safe_write.py`, reutilizando sus garantías (mismo directorio, permisos desde creación, `fsync`, limpieza) en lugar de convertir `AtomicWriter` en un escritor polimórfico. Alternativamente, añadir `AtomicTreeWriter` dentro de `safe_write.py` (como dice la spec §10.1); ambas sonviables, la separación reduce el riesgo de regresión en v1.0.

---

## 4. Formato `.bvault` propuesto (base de ambas modalidades)

> Todo lo que sigue es **PROPUESTA SUJETA A DICTAMEN DE SEGURIDAD**. Las longitudes y order se cierran en Fase 3 (spec §20) y los parámetros criptográficos los dictamina Seguridad (C-01, C-02). Este acta **no los aprueba**.

### 4.1 Cabecera (v2)

Campos según spec §12, con la salvedad CTO-2: `magic`(8), `version`(2, `0x0002`), `suite`(1), `kind`(1: `0x01` archivo / `0x02` carpeta), `flags`(1, máscara estricta F-09), `key_id`(16), `nonce_len`(1), `nonce_base`/`nonce_prefix`(12), `header_len`(4, **derivado de la serialización, 78 bytes fijos con el estado actual de la spec §12**), `plaintext_len`(8), `chunk_size`(4), `chunk_count`(8), `entry_count`(8, cero en modo archivo), `metadata_len`(4, `0` en v1.1), `metadata`(0). Big-endian. `header_len` y `flags` se validan antes de cualquier bucle (F-06, F-09).

`[HALLAZGO CTO-5 — compatibilidad]` La spec §6.1/§12 dice «se mantiene el formato v1.0 de operación única» y a la vez «el formato v1.1 propone `version = 0x0002`». No está definido si **todos** los archivos nuevos (incluidos los pequeños) pasan a v2 o solo streaming/carpeta, ni si v1.1 debe **leer** `.enc` v1. `core/integrity/format.py:65-69` rechaza `version != VERSION` con mensaje propio (CA-14). `[PROPUESTA CTO]` resolver en Fase 3 y registrar: (i) `version = 0x0002` para ambos modos nuevos; (ii) política de lectura v1 explícita —aceptar v1 solo si se decide, con analizador separado y sin degradación—; (iii) nunca auto-convertir. Decisión operativa Nivel 2 con revisión del CTO/PM; si cambiara el alcance, escalar al CO.

### 4.2 Manifiesto autenticado

Sección inicial del flujo de chunks. Entrada: `entry_type`(directorio/archivo), `path_len`, `path` UTF-8 canónico, `content_len`, `content_sha256` (spec §12). Directorios vacíos se representan explícitamente. Formato canónico, sin mapas de orden indeterminado ni marcas de tiempo locales; `entry_count` y la longitud total del manifiesto se acotan antes de asignar memoria (RNF-14). Cada entrada se autentica dos veces: por la etiqueta del chunk que la transporta y por el hash que se reverifica en restauración (spec §7.2, RF-27, CA-V11-02).

### 4.3 Nonce estándar: prefijo aleatorio + contador (sustituye la XOR propia)

`[COMPETE A SEGURIDAD — C-01 / F-01]`. La división exacta de bits **no se fija en este acta**; la spec debe corregir CTO-1 antes de remitirla.

```
IV_i = R || uint64_be(i)      # R aleatorio del SO, por operación; i = 0..N-1
IV_commit = R || uint64_be(valor_reservado)   # o clave derivada, según C-02
```

**Por qué el patrón NIST SP 800-38D §8.2.1 sustituye la construcción XOR propia** (`nonce_i = B XOR (0^32 || i)` del `F2-STREAMING-FORMAT.md` §3.2):

1. **No es una corrección de un ataque demostrado, sino de base de confianza.** El propio dictamen (`SEC-FORMAT-REVIEW.md` §3(a)) confirma que la XOR es *funcionalmente equivalente* en unicidad intra-archivo: los 4 bytes altos de `T_i` son cero y `nonce_i = B[0:4] || (B[4:12] XOR i)` es una biyección. La sustitución se justifica por **auditoría**, no por una falla explotable: Seguridad tuvo que hacer el álgebra para aceptarla, y eso es exactamente la señal de «diseño propio» que F-01 prohíbe.
2. **Contabilidad de invocaciones explícita.** En §8.2.1 el campo contador es un contador observable: las invocaciones restantes son `2^c − i` y el límite de la norma se aplica directamente. Con la XOR, el contador queda enmascarado en los 64 bits bajos; para saber cuántas invocaciones quedan hay que conservar `B` y reconstruir `i`. El truco «reservar `i = 2^64−1` para el commit» es una codificación *ad hoc* que `SEC-FORMAT-REVIEW.md` §3(b) tuvo que demostrar alcanzable solo con ese valor; en el patrón publicado, asignar el último valor del contador (o un dominio separado) es una decisión de asignación dentro de un modelo estándar.
3. **Separación de dominio del commit.** Bajo el patrón publicado, usar un valor de contador distinto o derivar `K_commit` (F-02) entra en la contabilidad normal de la clave. Bajo la XOR, la no superposición depende de una propiedad algebraica específica de esta fórmula y debe re-probarse si cambia el formato (p. ej., al añadir `kind`).
4. **Componibilidad con el límite por clave.** §8.2.1 define la familia `R || contador` y sus cotas; un esquema publicado compone con el presupuesto de invocaciones F-04. La XOR no hereda esa composición: F-04 sigue siendo necesario **incluso depois** de adoptar NIST.
5. **Advertencia honesta.** Adoptar NIST **no cierra F-04 por sí solo**: `R` por operación acota las invocaciones *por R*, no el total de invocaciones de una clave reutilizada en 708 archivos. El contador persistente/rotación de F-04 sigue siendo bloqueante. Además, el cambio de byte layout rompe el formato: debe fijarse junto con `version = 0x0002` (CTO-5).

### 4.4 AAD canónico

```
AAD_single = cabecera_v2 completa, byte a byte
AAD_i      = "BVCHNK01" || H_stream || uint64_be(i) || uint32_be(clen_i)
M_commit   = "BVCMIT01" || H_stream || uint64_be(chunk_count) || tag_N-1
```

`H_stream` es copia byte a byte de la cabecera **leída**, jamás una re-serialización (F-10; precedente implementado en `integrity/format.py:36`). Prefijos de dominio distintos entre chunk y commit y del magic `BLACKVLT`. Antes de usar cualquier campo para control de flujo se compara la serialización canónica esperada con la observada.

### 4.5 Commit y HKDF (F-02, F-08)

`[COMPETE A SEGURIDAD — C-02]`. `K_commit = HKDF-Expand(PRK, "BLACKVAULT/COMMIT/v1" || key_id || H_stream, 32)` derivada de la clave maestra, **nunca de `key_id`** (spec §15.3, RF-32; `SEC-FORMAT-REVIEW.md` §3(c)). Uso exclusivo: `commit_tag`. La API real de HKDF-Expand se confirma en Fase 2 (§6). Semántica honesta: **prueba de completitud de la secuencia**, **no key commitment** — AES--GCM no es AEAD comprometido (F-08). Se verifica siempre, también con `N = 1` y `clen_0 = 0` (F-07).

### 4.6 Cotas de DoS (propuestas, no aprobadas)

| Parámetro | Valor propuesto en la spec | Evaluación CTO |
|---|---|---|
| `chunk_size` | 1 MiB por defecto | Razonable; medir en Fase 2 (RNF-12). Validar `1 <= chunk_size`. |
| `MAX_CHUNK_SIZE` | 64 MiB | Cota de cabecera; coherente con el umbral operativo de 64 MiB (`DECISIONS.md` §39). |
| `MAX_FILE_SIZE` | 2^40 (1 TiB) | `[HALLAZGO]` **no es una cota de DoS útil** en discos menores (SEC §3(f), F-05). Hacer configurable con valor conservador y comprobar espacio libre con margen. Para el caso del CO (1.3 GB) hace falta cabida para origen + temporal + salida ≈ **2× el volumen más margen**. |
| `MAX_CHUNK_COUNT` | 2^32−1 | Coherente con el contador reservado y con `N` acotado. |
| `MAX_ENTRIES` (nuevo, carpetas) | a fijar en Fase 3 | Requerido por RNF-14; sin él el manifiesto puede crecer sin límite. |
| Longitud máxima de ruta (nuevo) | a fijar en Fase 3 | Requerido por spec §7.2 / RF-34. |
| Memoria residente | O(`chunk_size`) | Manifiesto con límite de entradas residentes o streaming. |

Todas las cotas se validan **antes** de cualquier bucle o asignación, en cifrado y en descifrado (RF-34, F-06). La suficiencia y los valores numéricos definitivos competen a Seguridad + QA con datos reales (C-03); este acta no los declara aprobados.

### 4.7 Política de concurrencia `[PROPUESTA CTO]`

La spec define la instantánea de fuentes pero no la concurrencia entre operaciones. Se propone, para Fase 3 y registro Nivel 2:

1. **Un escritor por salida.** Bloqueo exclusivo de archivo (`.bvault.lock` en el directorio de destino, o `fcntl`/`msvcrt` según SO) adquirido **antes** de crear el temporal y liberado tras `commit` o limpieza. Segundo escritor: **fallo rápido**, sin cola (evita espera ilimitada = DoS). API de bloqueo a verificar en Fase 2 en los SO objetivo.
2. **Fuentes.** Un único proceso enumera; un `re-stat` por archivo antes de leer. Cambios concurrentes (borrado, renombrado, tamaño, `mtime`, identidad) → **abortar sin salida**, con mensaje indistinguible (spec §7.2, RF-28). No se instala watcher ni se reintenta: la semántica es «estado en la enumeración».
3. **Presupuesto GCM por clave (F-04).** El contador persistente se reserva **antes** del primer chunk y se actualiza de forma atómica y crash-safe. Si el proceso muere tras reservar, el rango se **consume, nunca se reutiliza** (dirección segura del fallo). El detalle de persistencia y rotación lo dictamina Seguridad (C-01); la concurrencia de este contador es la parte crítica y debe probarse en C-04.
4. **Restauración.** El directorio de preparación es privado y distinto del destino final; ningún lector ve salida parcial. Bloqueo exclusivo sobre el destino desde el inicio de la promoción (ver CTO-4 para el caso «destino existente»).
5. **Progreso.** Informa de chunks/entradas, nunca de rutas absolutas completas en entornos compartidos (RNF-18); el log redacta clave, contraseña, nonce crudo y etiqueta (RNF-17).

---

## 5. Selección de bibliotecas — candidatas, NO verificadas

Criterio único (spec §11, `CTO-ARCHITECTURE.md` §4): **venv + versión fijada + instalación + prueba mínima ejecutada + registro real de versión/comando/salida/SO**. Sin esos cinco pasos, permanece como **CANDIDATA A VERIFICAR EN FASE 2**. Esta revisión no creó venv ni instaló nada.

| Tecnología | Estado | Criterio concreto de verificación en Fase 2 |
|---|---|---|
| Python 3 (runtime) | CANDIDATA A VERIFICAR | `python3 --version` real en venv; script mínimo; registrar SO. |
| `cryptography` / `AESGCM` | CANDIDATA A VERIFICAR (primera opción) | Fijar versión; ida y vuelta AES-256-GCM con clave 32 B y nonce 12 B; forzar `InvalidTag` con un bit modificado; registrar ambas salidas. **Nota:** `core/aead.py:2-3` ya importa la librería, pero un `import` **no es verificación** (no hay venv/versión/evidencia). |
| `PyNaCl` | CANDIDATA A VERIFICAR (alternativa) | Misma prueba; comprobar explícitamente si expone AES-256-GCM. Si no, queda descartada por RF-01. No se afirma el resultado. |
| HKDF-Expand (F-02) | CANDIDATA A VERIFICAR | Confirmar la API real en la versión fijada (p. ej. `cryptography.hazmat.primitives.kdf.hkdf`); derivación mínima con dominio separado; registrar versión y salida. **No se afirma disponibilidad.** |
| Marco de pruebas (`pytest` u otro) | CANDIDATA A VERIFICAR | Fijar versión; prueba mínima; registrar salida; soporte de fixtures para 708 archivos y 1.3 GB. |
| Bloqueo de archivos / ACL por SO (`fcntl`, `msvcrt`) | CANDIDATA A VERIFICAR | Probar lock exclusivo y permisos restrictivos en cada SO; documentar la limitación Windows ya registrada en `DECISIONS.md` §40. |
| Utilidades de hash/random (`hashlib`, `secrets`) | Estándar, **sin declarar verificadas** | Confirmar comportamiento en la versión de Python fijada; no requiere instalación, sí registro. |

Prohibidas instalaciones globales. Ninguna de estas entradas es una aprobación de tecnología.

---

## 6. Evaluación técnica de las propuestas de cierre (F-01..F-12, C-01..C-08)

> **Esta tabla no cierra ningún hallazgo ni condición.** Es una revisión de *soundness* técnico para que Seguridad dictamine. «Sound» significa «direccionalmente correcto y implementable», no «aprobado».

| ID | Propuesta de la spec | Evaluación CTO | Remite / condición |
|---|---|---|---|
| **F-01** ALTO | Patrón NIST SP 800-38D §8.2.1 en lugar de XOR | Dirección correcta (§4.3). **Incidencia CTO-1**: la división 64+64 recomendada da 16 B, incompatible con `nonce_len = 12`. | **Seguridad** fija r/c; C-01. CTO corrige la spec tras el dictamen. |
| **F-02** ALTO | HKDF con dominio separado para `K_commit` | Técnicamente correcta y factible; nunca desde `key_id`. Fórmula exacta en Fase 3. | **Seguridad** decide HKDF vs. clave única con argumento; C-02. |
| **F-03** ALTO | Batería adversarial antes de implementar | **Incidencia CTO-3**: secuenciación no alcanzable literalmente. | **PM + QA + Seguridad** definen la batería de referencia o la puerta de re-apertura; C-04. |
| **F-04** MEDIO | Presupuesto GCM por clave + rotación | Sound y **necesario aun con NIST**; requiere contador crash-safe y política de concurrencia (§4.7). | CTO + Seguridad + PM; C-01. Registrar en `DECISIONS.md`. |
| **F-05** MEDIO | Espacio libre + `MAX_FILE_SIZE` configurable | Sound; reforzar con comprobación de ~2× volumen y margen. | CTO + Backend + QA; C-03. |
| **F-06** MEDIO | Validación temprana de cotas | Sound en intención. **Incidencia CTO-2**: `header_len == 69` contradice los 78 B de la spec §12. Derivar de la serialización. | CTO + Backend + QA; C-03/C-06. |
| **F-07** MEDIO | Sin retorno anticipado en vacío; probar `N=1` | Sound; `aead.decrypt` ya verifica antes de devolver, pero hace falta la prueba P-25. | Seguridad + QA; C-04. |
| **F-08** BAJO | Renombrar a «completitud de secuencia» | Sound y necesario: evita falsa expectativa de key commitment. | Seguridad; C-02. |
| **F-09** BAJO | Máscara estricta de `flags` + campo `kind` | Sound. Precedente en `format.py:73-79`, pero ojo: `flags=0x01` produce `StreamingNotApprovedError`, mensaje distinto del genérico; verificar compatibilidad con C-08. | Code Reviewer + Seguridad; C-06/C-08. |
| **F-10** BAJO | AAD desde bytes leídos | Sound; ya implementado en v1.0 (`format.py:36`); extender a `H_stream` y `M_commit`. | Code Reviewer + Seguridad; C-06. |
| **F-11** BAJO | Umbral solo en cifrado; `flags` en descifrado | Sound. **Incidencia CTO-5**: no se dice si v2 aplica a ambos modos ni cómo se lee v1. | PM + CTO; C-07. Registrar decisión. |
| **F-12** MEDIO | Verificar biblioteca antes de código | Sound y bloqueante. Un `import` existente no sustituye la evidencia. | Backend + CTO; C-05. |
| **C-01** | Nonce resuelto | No cerrada. Depende de F-01/F-04 y de CTO-1. | Cybersecurity + CTO. |
| **C-02** | Separación de clave del commit | No cerrada. `SEC` §3(c) indica que un nonce distinto basta para GCM, pero recomienda HKDF por defensa en profundidad; **este acta no elige**. | Cybersecurity + CTO. |
| **C-03** | Cotas validadas con datos reales | No cerrada. Requiere espacio, limpieza y `chunk_size>=1` verificados. | CTO + Backend + QA. |
| **C-04** | Batería adversarial con evidencia | No cerrada. Ver CTO-3. | QA + Cybersecurity. |
| **C-05** | C1 cerrada en venv | No cerrada. | Backend + CTO. |
| **C-06** | Revisión de parseo/AAD/flags/sin re-salida/errores | No cerrada. | Code Reviewer + Cybersecurity. |
| **C-07** | Decisiones registradas + aprobación CO | No cerrada. Incluye CTO-5 y CTO-4. | PM + CO. |
| **C-08** | Error indistinguible | No cerrada. Atención a los mensajes propios de versión y de streaming no aprobado (`format.py:66-79`). | Cybersecurity + QA. |

**Conclusión de esta sección:** las 12 propuestas son **direccionalmente sound**, con tres incidencias de forma (CTO-1, CTO-2, CTO-3) y una de compatibilidad (CTO-5) que deben corregirse **antes** del envío a Seguridad. Ninguna constituye cierre efectivo: el cierre solo lo produce el dictamen documentado de Seguridad (spec Anexo A; CA-09).

---

## 7. Riesgos y decisiones pendientes

### 7.1 Riesgos técnicos adicionales detectados en esta revisión

| Riesgo | Impacto | Mitigación propuesta | Estado |
|---|---|---|---|
| CTO-1: IV de 16 B vs. `nonce_len = 12` | Alto — incompatibilidad de formato y rechazo por `_check_nonce` | Corregir la división de bits según dictamen de Seguridad | Abierto, bloqueante |
| CTO-2: `header_len` 69 vs. 78 | Medio — validación temprana rechaza archivos válidos o acepta inválidos | Constante única derivada del serializador | Abierto, bloqueante |
| CTO-3: batería antes de la implementación | Medio — C-04 inalcanzable en el orden literal | Definir batería de referencia o puerta de re-apertura | Abierto |
| CTO-4: promoción atómica de árbol sobre destino existente | Alto — árbol a medias / crash no consistente | Destino inexistente para atomicidad estricta; `fsync` de directorio; prueba de crash | Abierto |
| CTO-5: versión v2 y lectura de `.enc` v1 | Medio — pérdida de compatibilidad de lectura | Política explícita en Fase 3, analizador separado, sin degradación | Abierto |
| Concurrencia sobre presupuesto GCM (F-04) | Alto — reutilización de `(clave, nonce)` | Reserva atómica crash-safe; quemar rangos en duda (§4.7) | Abierto, compete a Seguridad |
| Manifiesto con rutas `../` autenticadas | Medio — escape del destino | Re-validación de rutas en restauración (RF-30) | Propuesto |
| 1 TiB como cota de DoS | Medio — agotamiento de disco | `MAX_FILE_SIZE` conservador + espacio libre ~2× + margen | Abierto |
| Limitación Windows de permisos/ACL | Medio — RF-16 no conforme | Documentar; ya registrado en `DECISIONS.md` §40 | Registrado |

### 7.2 Decisiones pendientes del CO (spec, §«Decisiones pendientes del CO», 1..8)

Ninguna tomada. Se listan con la recomendación **no aprobada** de la spec; este acta añade su juicio técnico donde aporta:

1. **Contenedor `.bvault` vs. árbol espejo** — recomendación: **B1**. Juicio CTO: coincide con el análisis de atomicidad y confidencialidad de nombres; CTO-4 debe resolverse dentro de B1. Afecta a CA-V11-02.
2. **Umbral exacto** — recomendación: mantener 64 MiB configurable, revisar solo con medición (RNF-12); descifrado no reevalúa (F-11). Juicio CTO: coherente con `DECISIONS.md` §39.
3. **Metadatos del FS** — recomendación: no conservarlos en v1.1. Juicio CTO: «árbol y nombres intactos» no exige permisos/propietario/fechas.
4. **Interfaz [10]/[11] vs. conmutador** — recomendación: opciones nuevas. Juicio CTO: preserva el contrato 00-09 y simplifica la prueba estática.
5. **Enlaces simbólicos y tipos no regulares** — recomendación: rechazo estricto; el directorio del CO tiene 0 symlinks.
6. **Semántica de instantánea** — recomendación: excluir archivos nuevos, abortar ante cambio; advertir en CLI.
7. **Gobernanza y publicación** — recomendación: publicación en GitHub como decisión separada (`DECISIONS.md` §32).
8. **Espacio y cotas** — recomendación: valor conservador configurable y comprobación con margen; **CTO-4 y el cálculo ~2× deben entrar en esta decisión**.

### 7.3 Decisiones Nivel 2 a registrar por el PM con revisión del CTO (no escalar al CO salvo cambio de alcance)

- Fachada criptográfica: conservar `aead.py` + `nonce.py` + `kdf.py` (§3).
- Separación de `AtomicTreeWriter` respecto de `AtomicWriter` (§3, CTO-4).
- Política de concurrencia y bloqueos por salida (§4.7).
- `header_len` derivado del serializador y política de versionado/lectura v1 (CTO-2, CTO-5).
- Valores finales de `UMBRAL_STREAMING`, `MAX_*` y `DEFAULT_CHUNK_SIZE` tras medición real (RNF-12).

### 7.4 Lo que este acta NO decide (compete a Seguridad)

División de bits de nonce (C-01), HKDF vs. clave única (C-02), suficiencia de cotas y evidencia adversarial (C-03/C-04), verificación de biblioteca (C-05), revisión de parseo/AAD/flags (C-06) y confirmación de error indistinguible (C-08). **No se adelanta ninguno de estos dictámenes.**

---

## 8. Cierre

Veredicto: **VIABLE CON CONDICIONES**. La arquitectura de los dos modos es implementable y comparte un único pipeline de streaming; el bloqueo de Seguridad está instrumentado en código y debe permanecer. Antes de remitir a Seguridad deben corregirse CTO-1 (IV de 128 bits incompatible con `nonce_len = 12`), CTO-2 (`header_len` 69 vs. 78) y CTO-3 (secuenciación imposible de la batería adversarial), y debe decidirse CTO-5 (versionado y lectura v1). Las propuestas F-01..F-12 y las rutas C-01..C-08 son técnicamente sound en su dirección, pero **ninguna queda cerrada por este acta**: el cierre exige el dictamen documentado de Seguridad, la verificación real de Fase 2, las decisiones del CO y la puerta F1-05.

No se han programado, instalado ni modificado archivos de código, spec ni actas distintas de esta. No se afirma prueba ejecutada alguna.

---

**Nota de corrección:** en el encargo se escribió «patrón NISTR SP 800-38D 8.2.1»; se interpreta, por corrección del propio solicitante, como **«patrón NIST SP 800-38D 8.2.1»**. El sentido es idéntico y así se usa en todo el documento.
