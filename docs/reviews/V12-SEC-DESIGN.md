# BLACKVAULT v1.2 — Dictamen de Seguridad del diseño

- **Documento:** `docs/reviews/V12-SEC-DESIGN.md`
- **Rol:** Cybersecurity Engineer — Departamento de Ingeniería (Hermes).
- **Fecha:** 2026-11-27 (CST, UTC-06:00).
- **Fase:** Puerta de Seguridad del incremento v1.2 (anterior a cualquier implementación).
- **Régimen:** **SOLO LECTURA.** No se ha programado, instalado, cifrado, descifrado ni ejecutado prueba funcional alguna; no se han modificado spec, actas previas, `DECISIONS.md`, barreras ni estado del producto. **Único archivo escrito en el repositorio: el presente acta.**
- **Objeto:** emitir el dictamen que la spec v1.2 declara bloqueante (§20 «Puerta de Seguridad») sobre: (1) la cota `STREAM_MAX_FILE_SIZE`, (2) `InsufficientSpaceError`, (3) `BLACKVAULT_SPACE_FACTOR`, (4) extensión `.bvault` y verificación streaming en `[06]`/`[07]`, (5) reutilización del pipeline v2 en `[01]`/`[02]`, (6) ausencia de filtro por tipo de archivo y (7) el estado de `P-V12-REAL`.

## 0. Documentos y código leídos (sin modificar)

**Leídos íntegramente:** `docs/spec/BLACKVAULT-V1.2-SPEC.md` (614 líneas, r2), `docs/reviews/V12-BA-REVIEW.md` (143 líneas), `docs/reviews/V12-CTO-ARCHITECTURE.md` (207 líneas), `docs/reviews/V11-SEC-FINAL-CLOSURE.md` (164 líneas) y `DECISIONS.md` (puntos 14 y 15, líneas 46-47; además v1.1-1..13 para contexto).

**Código leído en modo solo lectura:** `config/settings.py`, `errors/exceptions.py`, `files/paths.py`, `files/walk.py`, `core/streaming.py`, `integrity/format.py`, `integrity/verifier.py`, `services/{encryption,decryption,verification,info}_service.py`.

**Comandos ejecutados (solo lectura):** `df -h <HOME>/Downloads`, listado de `docs/reviews/`, `git status --short`.

**Convenciones:** `[OBSERVADO]` = cita literal de documento o estado real verificado. `[DICTAMEN]` = decisión de Seguridad emitida aquí. `[CONDICIÓN]` = barrera que debe satisfacerse antes de escribir código. `[PENDIENTE]` = actividad no ejecutada y condicionada a hecho externo. `[RESIDUAL]` = observación no bloqueante.

> Este acta **no autoriza implementación**, no conmuta barreras, no cierra decisiones de Nivel 2/3, no declara tecnología verificada, no sustituye la autorización operativa (D-5) ni la autorización expresa de publicación (D-7). Confirma, corregir o rechazar únicamente lo que compete a Seguridad.

---

## 1. Veredicto

> ## **IMPLEMENTACIÓN V1.2 APROBADA CON CONDICIONES**

El diseño es **cryptográficamente sound**: reutiliza sin cambios el formato v2 y las fijaciones SF-1..SF-5 ya cerradas en `V11-SEC-FINAL-CLOSURE.md`, no introduce algoritmos propios, no acumula payload en memoria, no añade filtro por tipo de contenido y conserva el analizador v1 separado. No existe fallo criptográfico demostrado ni vulnerabilidad crítica o alta en el diseño.

No se aprueba sin reservas porque subsisten **cuatro barreras de Seguridad** (cota de tamaño, texto exacto y manejo de la `OSError` del error de espacio, singularidad de la autenticidad en `[06]`/`[07]`, y registro del sufijo de `[02]`) y porque **la autorización operativa (D-5) y la decisión Nivel 2 de la cota (D-9) no son competencia de este acta**. Se dictamina, por tanto, **APROBADA CON CONDICIONES**: el trabajo puede implementarse **solo después** de satisfacer C-1..C-8 (§4) y con la autorización operativa correspondiente.

**Decisión explícita sobre `[01]`/`[02]`:** **SÍ, pueden implementarse** —pero no ahora. Véase §5.

---

## 2. Tabla de puntos dictaminados

| # | Punto | Estado | Evidencia / base del dictamen |
|---|---|---|---|
| 1 | Cota `STREAM_MAX_FILE_SIZE` (2 GiB → 8 GiB o eliminación) | **CERRADO** (Seguridad fija 8 GiB; rechaza eliminación). Ejecución CA-V12-16/P-V12-15 sigue **PENDIENTE** | spec §10.5; `settings.py:38-40`; `streaming.py:75,98,126`; `format.py:200`; C-03/v1.1-8. Véase §3.1. |
| 2 | `InsufficientSpaceError`: texto, oráculo, secretos, distinción de clases | **CERRADO** condicionado al texto exacto de §3.2 y al manejo de `OSError` | spec §7.4/§14.1/§15.4 NS-1; `exceptions.py:84-95` (no existe la clase); `folder_service.py:55-66`. Véase §3.2. |
| 3 | `BLACKVAULT_SPACE_FACTOR`, mínimo 1.0, default 2.0 | **CERRADO** con condición documental (C-6) | `DECISIONS.md:47` (D-2, cerrada); spec RF-V12-13/§16 R-2; `V11-SEC-FINAL-CLOSURE.md` §2.3. Véase §3.3. |
| 4 | Extensión `.bvault`, distinción `.enc`, sufijo `[02]`/`[11]`, `[06]`/`[07]` streaming sin segunda autenticidad | **CERRADO** en lo criptográfico; **ABIERTO** el sufijo determinista (D-10, Nivel 2) | `DECISIONS.md:47` (D-1); `paths.py:29-37,71-79`; `verifier.py:37-50`; `streaming.py:222-245,288-301`. Véase §3.4. |
| 5 | `[01]`/`[02]` reutilizan pipeline v2 aprobado (SF-1..SF-5) | **CERRADO** — confirmado sin cambios | `format.py:117-118,120-121,150-175`; `streaming.py:9-24,103-147,128-143`; `kdf.py` vía `V11-SEC-FINAL-CLOSURE.md` §2.5; spec §10.3. Véase §3.5. |
| 6 | Sin filtro por tipo; symlinks/tipos no regulares | **CERRADO** con condición documental (C-7) | `paths.py:15-26` (`is_file()`, sin mirar extensión); `walk.py:53-61,80-83` (rechazo estricto v1.1-5); spec §6.2/RF-V12-16. Véase §3.6. |
| 7 | `P-V12-REAL` sobre `Photos-1-005` | **ABIERTO / PENDIENTE** — no se afirma ejecución | spec §19.3/`DECISIONS.md:47`; `df -h` ejecutado por este auditor (§3.7). Véase §3.7. |

**Resumen: 6 CERRADOS (2 con condición documental, 1 con condición de texto) · 1 ABIERTO por diseño (D-10, Nivel 2) · 1 PENDIENTE por naturaleza (`P-V12-REAL`).**

---

## 3. Dictamen detallado

### 3.1 Punto 1 — Cota de tamaño: **CORREGIR, fijar 8 GiB; RECHAZAR eliminación**

`[OBSERVADO]` `settings.py:38-40` fija `STREAM_MAX_FILE_SIZE = 2 * 1024 ** 3` (2 GiB), configurable por `BLACKVAULT_STREAM_MAX_FILE_SIZE`. `[OBSERVADO]` La cota se aplica en escritura (`streaming.py:98` y `:75` / `_materialize_chunks`) y en lectura (`format.py:200`), y siempre lanza `UnsupportedFormatError`. `[OBSERVADO]` Los CAs actuales (200 MiB, 1.3 GiB, `streaming.py` y spec §18) están por debajo de 2 GiB, de modo que una batería así pasaría y el caso real de 5.1 GiB seguiría fallando (CTO-V12-1, confirmado por código, no solo por documento).

`[DICTAMEN]` **Se acepta la corrección propuesta (opción a) y se fija la cota operativa en 8 GiB como valor por defecto**, conservando `BLACKVAULT_STREAM_MAX_FILE_SIZE` como configurable. **Se rechaza la opción (b) de eliminar la cota.**

Justificación (seguridad vs. disponibilidad):
- **Disponibilidad:** 2 GiB es una frontera heredada que contradice el objetivo del incremento y reproduce exactamente el mensaje engañoso que se pretende suprimir. 8 GiB cubre el caso real de 5.1 GiB con holgura (~1.57×) sin alterar ni un byte del formato.
- **Seguridad:** la cota **no es una fijación SF** (spec §12) pero sí es el límite explícito frente a abuso de recursos que C-03/v1.1-8 (`V11-SEC-FINAL-CLOSURE.md` §2.3) consideró parte del control de cotas con datos reales. Eliminarla dejaría como único límite el espacio físico, `MAX_CHUNK_COUNT = 2^32-1` y el presupuesto GCM de 2^32: una frontera difusa, dependiente del disco y de la resistencia del sistema a operaciones largas. Mantener **8 GiB como techo explícito** preserva la defensa en profundidad y acota la superficie de DoS.
- La ampliación **no elude la física del disco**: con factor 2.0 siguen exigéndose ≈10.3 GiB libres para 5.1 GiB (≈5.2 GiB con factor 1.0); la guarda de espacio permanece obligatoria y se ejecuta antes del temporal (C-2).
- Archivos >8 GiB seguirán siendo rechazados con `UnsupportedFormatError` de **cota**, mensaje legítimo que **no debe confundirse** con insuficiencia de espacio (§14.1). Debe documentarse en la guía de usuario.

`[CONDICIÓN]` Registro de la cota en `DECISIONS.md` por el PM (D-9, Nivel 2) y ejecución de CA-V12-16 / P-V12-15 con archivo >2 GiB y `df -h` previo. Mientras no se ejecuten, **no se afirma** que la cota esté verificada en producto.

### 3.2 Punto 2 — `InsufficientSpaceError`: **APROBAR** con texto exacto y reglas de oráculo

`[OBSERVADO]` `InsufficientSpaceError` **no existe** hoy en `errors/exceptions.py:8-129`; la guarda `folder_service.py:55-66` lanza `UnsupportedFormatError` tanto por insuficiencia (`:65-66`) como por `OSError` al consultar `disk_usage` (`:63-64`). `[OBSERVADO]` `UnsupportedFormatError` (`:92-95`) y `AuthenticationError` (`:84-87`, alias `TruncatedFileError` en `:129`) son clases distintas; C-08 exige mensaje uniforme para toda manipulación.

`[DICTAMEN]` **Aprobada** la clase nueva como **subclase directa de `BlackVaultError` y hermana de `UnsupportedFormatError`**, lanzada desde la guarda compartida **antes** de crear cualquier temporal (antes de `AtomicWriter.__enter__`, `safe_write.py:25-31`), también en la rama `OSError`. Se fija el siguiente **texto exacto** (NS-1 queda cerrado):

> **Espacio insuficiente: se requieren {R} bytes (≈{X} GiB, factor actual F={F}), hay {A} bytes libres (≈{Y} GiB) en {Z}. Libere al menos {R−A} bytes o elija otro destino. No se realizó ninguna operación.**

Para la rama `OSError` (no se puede determinar el espacio) **se usa la misma clase pero sin cifras inventadas**:

> **Espacio insuficiente: no se pudo determinar el espacio libre en {Z} (factor actual F={F}). No se realizó ninguna operación.**

Análisis oráculo / secretos:
- **No crea oráculo criptográfico.** La clase decide sobre estado del sistema de archivos; es **independiente de la clave y del resultado de las etiquetas GCM**. `{R}` deriva del tamaño del archivo de entrada (o de `header.plaintext_len`, campo en claro ya legible por cualquier lector del contenedor) y del factor de configuración; `{A}` y `{Z}` son estado público del SO. El mensaje **no revela si una clave es correcta**, ni si un tag es válido. La verificación de autenticidad sigue convergiendo en el mensaje uniforme de `AuthenticationError` (C-08 intacto).
- **No filtra secretos.** El mensaje contiene **solo** cifras de espacio, el volumen de destino y el factor activo. **Prohibido** incluir clave, `key_id`, ruta del almacén de claves, nonce, tag, ni detalle de la primitiva, en texto, hex ni Base64. El factor `F` es configuración pública del entorno, no secreto.
- **Distinción de clases verificable:** espacio → texto de arriba; formato/cota (incluida la cota de 8 GiB mientras no se ejecute) → «Formato o cota no soportada; no se realizó ninguna operación.»; autenticidad → «Clave incorrecta o archivo manipulado; verificación fallida, no se generó salida.». Ninguna de las tres comparte texto. Queda prohibido reclasificar una manipulación de campo cubierto por AAD como error de espacio o de formato (H-3, `streaming.py:195-219`).

`[CONDICIÓN]` CA-V12-10 debe comprobar los tres textos, la rama `OSError`, la ausencia de temporales y la búsqueda de secretos sembrados (CA-V12-13) antes de dar por cerrado este punto en producto.

### 3.3 Punto 3 — `BLACKVAULT_SPACE_FACTOR` con mínimo 1.0: **APROBAR** (sin ampliar el margen)

`[OBSERVADO]` D-2 está **cerrada por el CO** (`DECISIONS.md:47`): default ≈2× + 64 MiB, variable de entorno opcional hasta mínimo 1.0, con único residual NS-2 a Seguridad. `[OBSERVADO]` spec RF-V12-13 fija nombre, default 2.0, mínimo 1.0 y rechazo operativo de valores <1.0.

`[DICTAMEN]` **Se aprueba el mínimo 1.0 tal como lo registró el CO; no se limita más. El default permanece en 2.0 y no se modifica.** No corresponde a Seguridad reabrir D-2.

Riesgo y mitigación: reducir el factor a 1.0 elimina la duplicación de margen; el riesgo real es un **fallo a mitad de operación** si el sistema escribe más de lo estimado. Se acepta porque: (a) el sobrecoste del contenedor v2 sobre `plaintext_len` es pequeño y acotado (78 bytes de cabecera + 16 de commit + 28 bytes por chunk de metadatos/tag; ≈146 KiB para 5.1 GiB con chunks de 1 MiB), ampliamente cubierto por el margen fijo de 64 MiB que **se mantiene en todos los casos**; (b) la promoción es atómica y un fallo no deja salida definitiva (`streaming.py:282-285`, `safe_write.py`); (c) la guarda sigue siendo fail-closed. Incluso con 1.0 hacen falta ≈5.2 GiB para 5.1 GiB: **la herramienta no inventa capacidad**.

`[CONDICIÓN]` (C-6) Documentar en README/manual que reducir el factor aumenta el riesgo de fallo a mitad de operación; rechazar operativamente valores <1.0 **antes** de cualquier lectura o temporal; nunca omitir la guarda ni el margen de 64 MiB. Sin esto, la aprobación no cubre la implementación.

### 3.4 Punto 4 — Extensión `.bvault` y verificación streaming: **APROBAR**; sufijo en Nivel 2

`[OBSERVADO]` D-1 cerrada por el CO (`DECISIONS.md:47`): v2 individual → `.bvault`; `.enc` reservado a v1. `[OBSERVADO]` `paths.py:29-31` añade hoy `.enc`; `:34-37` solo recorta `.enc`; `[11]` produce `_restored` (`:76-79`). `[OBSERVADO]` `verifier.py:37-46` (`verify_v2`) llama a `streaming.py:288-301` (`authenticate_stream_bytes` → `io.BytesIO(bytes(blob))`); `info_service.py:15-20` usa `structural_check_v2` y no recibe clave. **No existen** `authenticate_stream_file` ni `verify_v2_stream` en el código actual.

`[DICTAMEN]`
- **Extensión: aprobada y fuera de debate.** La versión de cabecera (`0x0002` vs `0x0001`) y el `kind` (`0x01` archivo vs `0x02` carpeta) son el mecanismo de distinción; la extensión es solo un rótulo. `.enc` v1 conserva su analizador separado (`format.py:60-108`, `peek_version` `:233-242`) sin degradación ni conversión (RF-V12-06). Cero riesgo criptográfico nuevo. Se cierra NS-3 en lo que compete a Seguridad: `entry_count = 0` para `kind = 0x01` **ya está implementado** (`streaming.py:81-91`, `format.py:204-205`) y no altera `header_len = 78`.
- **`[06]`/`[07]`: aprobada la verificación streaming** como envoltorio delgado `authenticate_stream_file(key, key_id, path)` → `_authenticate_stream(reader, sink=None)` (`streaming.py:222-245`) y `verify_v2_stream(path, key, key_id)` en `verifier.py`. **Una sola autenticidad**: queda prohibido reimplementar la verificación o invocar una segunda copia; `valid = True` solo tras agotar todos los tags y verificar `commit_tag`; sin materialización del contenedor en RAM; sin entrega de contenido a la CLI; **sin invocar `require_approval()`** (operación de solo lectura, R-3); cero nonces/etiquetas/claves en logs. Con esto se cierra NS-4 (residual R-1 de v1.1) para el caso de archivo individual.
- **`[07]` (D-3): requisito de Seguridad.** En ningún caso se presentarán campos de un contenedor no autenticado como fiables. Se admite cualquiera de las dos vías de la spec —verificación completa propagando `KeyMaterial` desde la CLI, o etiqueta explícita «sin verificar»— siempre que la segunda sea visible al usuario y no sugiera integridad comprobada. La elección concreta sigue siendo D-3 (CTO/BA/Seguridad/PM), no la impone este acta.
- **Sufijo `[02]` frente a `[11]`: ABIERTO (D-10, Nivel 2 PM/CTO).** Hoy `.dec` y `_restored` ya difieren, pero `CTO-V12-5` exige un sufijo **propio, determinista y documentado** para archivo v2 antes de Fase 3. No es hallazgo criptográfico, pero una colisión provocaría sobreescritura del resultado de otra operación: se clasifica como **condición bloqueante de código** (C-4).

### 3.5 Punto 5 — Reutilización del pipeline v2 en `[01]`/`[02]`: **CONFIRMADO sin cambios**

`[OBSERVADO]` Cabecera de 78 bytes derivada de `HEADER_V2_STRUCT` (`format.py:117-118`, `>8sHBBB16sB12sIQIQQI`), nunca literal. `[OBSERVADO]` Dominios `AAD_CHUNK_DOMAIN = b"BVCHNK01"` y `COMMIT_DOMAIN = b"BVCMIT01"` (`format.py:120-121`); AAD = domain + `header.raw` + `uint64_be(i)` + `uint32_be(clen_i)` (`streaming.py:129-132`, `202-205`); `M_commit` + HKDF-Expand con dominio separado desde la clave maestra (`streaming.py:140-146`, `209-219`; `kdf.py`, verificado en `V11-SEC-FINAL-CLOSURE.md` §2.5). `[OBSERVADO]` Nonce = `R` aleatorio 32 bits + contador global monótono por clave de 64 bits (`settings.py:29-31`; `nonce.py`, verificado en el cierre §2.1); presupuesto 2^32 y reserva atómica crash-safe con quema de rangos (ídem); invocación del commit contabilizada (`streaming.py:107`).

`[DICTAMEN]` **Confirmado: `[01]`/`[02]` pueden reutilizar el pipeline tal cual, sin tocar SF-1, SF-2, SF-3, SF-4 ni SF-5.** No se modifica el nonce global, el presupuesto 2^32, el HKDF, el AAD ni la cabecera de 78 bytes. `kind = 0x01` y `entry_count = 0` permanecen. Cualquier cambio en esas fijaciones **reabre este dictamen** y exige una nueva revisión criptográfica. La cota de tamaño (§3.1) no es una fijación SF: su ajuste no altera el formato, pero sí debe registrarse como decisión Nivel 2. `[01]`/`[02]` consumen la **misma reserva global de nonces por clave** que `[10]`/`[11]`; no se crea un contador ni un almacén de estado paralelo.

### 3.6 Punto 6 — Sin filtro por tipo de archivo: **CONFIRMADO**

`[OBSERVADO]` `paths.py:15-26` (`validate_input_file`) solo exige que la ruta resuelva y sea `is_file()`; **no inspecciona magic bytes, extensión ni contenido**. `[OBSERVADO]` `walk.py:53-61` usa `lstat` y rechaza enlaces simbólicos y tipos no regulares en carpetas; `revalidate()` (`:80-83`) mantiene la política durante la operación. `[OBSERVADO]` No existe ninguna lista de extensiones permitidas ni código de sniffing en los archivos leídos. `[OBSERVADO]` `Photos-1-005` tiene 1326 archivos regulares y 0 symlinks (spec §«Estado real verificado»; dato citado de la spec, no verificado de nuevo por este auditor).

`[DICTAMEN]` **Confirmado: no hay sniffing ni exclusiones por extensión o tipo de contenido** en ninguna capa; las fixtures ISO/ZIP/HEIC/MP4 de §19.1 son archivos renombrados y la extensión es un rótulo. Se mantienen sin cambio: (a) la política v1.1-5 de **rechazo estricto de symlinks y tipos no regulares para `[10]`/`[11]`** (`DECISIONS.md:40`); (b) en `[01]`/`[02]`, el archivo individual se procesa tal cual sin rechazo por su contenido (RF-V12-16).

`[CONDICIÓN]` (C-7) Documentar explícitamente en el manual el comportamiento de `validate_input_file` con symlinks en archivos individuales: `resolve(strict=True)` sigue el enlace y `is_file()` acepta un symlink que apunta a un archivo regular. Si el producto decide rechazarlos también en `[01]`/`[02]`, debe hacerse con `lstat` como cambio de código registrado y revisado, **no introduciendo nunca un filtro por tipo de contenido**.

### 3.7 Punto 7 — `P-V12-REAL`: **NO EJECUTADA; NO SE AFIRMA; USUARIO DEBE ASEGURAR ESPACIO**

`[OBSERVADO]` `DECISIONS.md:47` registra que, con 1.8 GiB libres en el momento de la decisión, sigue siendo imposible cifrar 5.1 GiB y que el usuario debe liberar espacio. `[OBSERVADO]` La spec §19.3 declara `P-V12-REAL` **PENDIENTE** por espacio y por D-9, y lo procesa con `[10]`/`[11]` (es una **carpeta** de 1326 archivos; no es archivo individual y no va por `[01]`/`[02]`).

`[OBSERVADO — discrepancia verificada por este auditor]` `df -h <HOME>/Downloads` ejecutado al emitir este acta devuelve `/dev/disk1s1 177Gi 127Gi 31Gi 81% /System/Volumes/Data`, es decir, **≈31 GiB libres en el momento del dictamen**, no 1.8 GiB. Este acta **no afirma** la cifra histórica como estado actual ni inventa un disco lleno: registra ambas mediciones con su fecha. El cambio de espacio no convierte la prueba en ejecutable.

`[DICTAMEN]` **`P-V12-REAL` permanece PENDIENTE y NO se afirma su ejecución ni su resultado.** El espacio es condición **necesaria pero no suficiente**: subsisten (i) ausencia de dictamen operativo vigente antes de esta puerta, (ii) D-9 sin resolver en producto (la cota de 2 GiB haría fallar 5.1 GiB con `UnsupportedFormatError`), (iii) ninguna implementación de streaming en `[01]`/`[02]` ni de la cota corregida, (iv) falta de autorización operativa (D-5). **Ningún acta puede registrar `P-V12-REAL` como pasada sin `df -h` previo, comandos reales con `[10]`/`[11]`, `key_id`, árbol/hashes 1326/1326, salida de `[06]`, RSS y versiones de dependencias.**

`[CONDICIÓN]` (C-8) Antes de la ejecución real, el usuario debe verificar `df -h` sobre el volumen de destino y **liberar espacio si el libre no alcanza lo exigido por la guarda configurada** (≈10.3 GiB con factor 2.0; ≈5.2 GiB con factor 1.0; siempre +64 MiB). Si el espacio actual basta pero D-9 o la autorización siguen abiertos, la prueba **no se ejecuta** y se documenta el bloqueo por cota/gobernanza, sin confundirlo con espacio. Registrar el hecho en `DECISIONS.md` y en el acta de QA **solo cuando ocurra**, nunca por adelantado.

---

## 4. Condiciones que bloquean código

Estas barreras son **acumulativas**; el incumplimiento de cualquiera de ellas impide escribir código de v1.2.

| ID | Condición | Competencia |
|---|---|---|
| **C-1** | Fijar `STREAM_MAX_FILE_SIZE` a **8 GiB** por defecto en `settings.py`, conservando `BLACKVAULT_STREAM_MAX_FILE_SIZE`; **no eliminar la cota**. Registrar D-9 en `DECISIONS.md`. | Seguridad (dictamen) + PM (Nivel 2) |
| **C-2** | Implementar `InsufficientSpaceError` con el **texto exacto** de §3.2, subclase directa de `BlackVaultError`, lanzada desde la guarda compartida **antes de cualquier temporal**, con variante sin cifras para `OSError`. Sin secretos; sin oráculo; C-08 intacto. | Seguridad |
| **C-3** | Extraer la guarda a `files/space.py::ensure_free_space` con **una sola implementación** y tres llamadores (`[01]`, `[02]`, `[10]`/`[11]`); default `factor = 2.0` + 64 MiB; fail-closed si `disk_usage` falla. | Arquitectura + Seguridad |
| **C-4** | Registrar antes de Fase 3 el **sufijo determinista propio de `[02]`**, distinto de `_restored` (D-10), y aplicar `.bvault` a v2 individual / `.enc` solo a v1 en `paths.py`. | PM/CTO (Nivel 2) |
| **C-5** | `[06]`/`[07]`: **una sola autenticidad** vía `authenticate_stream_file` → `_authenticate_stream(sink=None)` y `verify_v2_stream`; sin segunda implementación, sin RAM completa, sin `require_approval()`, sin contenido a la CLI; `[07]` nunca presenta campos no autenticados como fiables (D-3). | Seguridad |
| **C-6** | `BLACKVAULT_SPACE_FACTOR`: default 2.0, mínimo 1.0, rechazo operativo de <1.0 antes de cualquier lectura; documentar el riesgo de margen reducido; mantener siempre el +64 MiB. | Seguridad (aprobado) + Documentación |
| **C-7** | No introducir sniffing ni filtro por extensión/tipo; conservar rechazo estricto de symlinks/tipos no regulares en `[10]`/`[11]`; documentar el comportamiento con symlinks en `[01]`/`[02]`. | Seguridad |
| **C-8** | Autorización operativa (D-5) y registro de D-3/D-9/D-10 antes de programar; `P-V12-REAL` **no se ejecuta ni se afirma**; verificar `df -h` y liberar espacio si la guarda no se satisface. | CO/PM + usuario |

**No son condiciones de Seguridad** (y este acta no las concede): D-5 (autorización de implementación), D-6 (espacio para la prueba real), D-7 (publicación en GitHub, exige autorización expresa separada) y D-8 (entrega multiplataforma). La verificación de bibliotecas en Fase 2 permanece como **CANDIDATA A VERIFICAR**; este dictamen no declara ninguna verificada.

---

## 5. Decisión explícita: ¿pueden implementarse `[01]`/`[02]`?

> **SÍ — bajo el régimen «APROBADA CON CONDICIONES».**

El diseño de `[01] Encrypt File` y `[02] Decrypt File` sobre el pipeline v2 está **aprobado en lo criptográfico**: reutiliza SF-1..SF-5 sin cambios, no duplica criptografía, no acumula payload en memoria, promueve solo tras verificar todos los tags y el commit, conserva `.enc` v1 y aplica `.bvault` a v2 individual por decisión ya registrada del CO. **No hay objeción de Seguridad a la implementación en sí.**

La implementación **no puede iniciarse ahora**: debe esperar a C-1..C-8 y a la autorización operativa (D-5). Si se modifica cualquier fijación SF-1..SF-5, si se elimina la cota en lugar de fijarla en 8 GiB, o si se introduce una segunda implementación de autenticidad en `[06]`/`[07]`, **esta aprobación queda sin efecto y se reabre el dictamen**. La prueba real sobre `Photos-1-005` no forma parte de esta aprobación: sigue PENDIENTE y se ejecuta, en su momento, por `[10]`/`[11]`.

---

## 6. Declaración final

Se declara que, en la elaboración de este acta, **no se ha programado, instalado, cifrado, descifrado ni ejecutado prueba funcional alguna**; no se han modificado la spec v1.2, las specs v1.1/v1.0, `DECISIONS.md`, el cierre de Seguridad, las revisiones previas, barreras ni estado del producto. Los comandos ejecutados (`df -h`, listado de directorio, `git status --short`) son de solo lectura. La discrepancia de espacio documentada en §3.7 se reporta como dato verificado, no como suposición. **Único archivo escrito: el presente acta.**

Este acta **cierra NS-1, NS-2, NS-3, NS-4 y NS-5/D-9 en el ámbito de Seguridad** con las condiciones de §4; no autoriza implementación, no declara tecnología verificada, no cierra decisiones Nivel 2/3 ni sustituye la aprobación del CO.

**Veredicto: IMPLEMENTACIÓN V1.2 APROBADA CON CONDICIONES.**
