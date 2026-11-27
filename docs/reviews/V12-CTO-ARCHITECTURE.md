# BLACKVAULT v1.2 — Revisión de arquitectura (CTO / Software Architect)

**Documento:** `docs/reviews/V12-CTO-ARCHITECTURE.md`
**Autor:** CTO / Software Architect — Departamento de Ingeniería (Hermes)
**Fecha:** 2026-11-27 (CST, UTC-06:00)
**Fase:** Fase 1 del incremento v1.2 — revisión técnica de la spec, previa a Seguridad.
**Régimen:** **SOLO LECTURA.** No se ha programado, instalado ni modificado código, spec, actas previas, `DECISIONS.md` ni estado del producto. Único archivo escrito: el presente acta. No se han ejecutado pruebas criptográficas, de integridad, de rendimiento ni la prueba real sobre `Photos-1-005`.
**Encargo:** validar que reutilizar el pipeline v2 aprobado para `[01] Encrypt File` y `[02] Decrypt File` sea técnicamente viable **sin duplicar criptografía**, **sin acumular payload en memoria**, **manteniendo `.enc` v1 legible**, con **`.bvault` para v2 individual** y con **`InsufficientSpaceError` distinta de `UnsupportedFormatError`**; confirmar que la guarda por defecto ≈2× + 64 MiB se conserva y que el factor configurable con mínimo 1.0 queda fuera de este dictamen.

## 0. Documentos leídos y evidencia de disco

Leídos íntegramente, sin modificarlos:

| Documento | Uso en esta revisión |
|---|---|
| `docs/spec/BLACKVAULT-V1.2-SPEC.md` (494 líneas) | Fuente de requisitos RF-V12-01..16, RNF-V12-01..08, §7, §10, §13, §14.1, §15, §18, §19, §20 y decisiones D-1..D-8. |
| `docs/reviews/V11-SEC-FINAL-CLOSURE.md` (164 líneas) | Cierre de F-03/04/05/07/12 y C-01/03/04/05/06/07/08; autorización de streaming para `[10]`/`[11]` (§1.2); residual R-1 sobre `[06]` (§5, punto 3); recomendación al CTO de atender R-1 (§6, punto 4). |
| `docs/reviews/V11-CTO-ARCHITECTURE.md` (341 líneas) | Arquitectura v1.1 que se conserva: capas (§2.3), una sola implementación (§2.1/§2.2), grafo de dependencias, CTO-1..CTO-5. |
| `DECISIONS.md` | Punto 14 (`:46`) y punto 15 (`:47`) — alcance v1.2, D-1 y D-2; v1.1-8 (`:43`) — guarda ≈2× + margen; v1.1-12/13 (`:44-45`) — barrera activada y operación real v1.1. |

Código leído en modo solo lectura, contrastando la spec con el estado real (la viabilidad se juzga contra código, no contra documentación):

- `[OBSERVADO]` **`core/streaming.py` ya es el coordinador reutilizable.** `encrypt_stream_to_file` (`streaming.py:173-192`) consume un **iterador de chunks** y escribe vía `AtomicWriter`; `decrypt_stream_to_file` (`:268-285`) abre el contenedor y escribe cada chunk verificado a un temporal, promoviendo solo tras `_authenticate_stream`. `_authenticate_stream` (`:222-245`) recibe un **reader y un `sink` opcionales** y es independiente del destino. No hay lista de chunks ni de plaintexts en estas variantes (H-2, `streaming.py:15-19`). **No hace falta una nueva fachada criptográfica.**
- `[OBSERVADO]` **Barrera ya activada en el árbol actual:** `settings.py:22` `STREAMING_APPROVED = True` (v1.1-12, `DECISIONS.md:44`). Las cuatro funciones de cifrado/descifrado invocan `require_approval()` (`streaming.py:42-44,161,183,256,274`); los servicios v1.2 las llamarán sin tener que conmutar nada. El acta `V11-SEC-FINAL-CLOSURE.md` §1.2 la describía en `False` en el momento de su auditoría; el vuelco posterior compete al PM y ya está registrado.
- `[OBSERVADO]` **`[01]`/`[02]` siguen siendo de operación única:** `encryption_service.py:16-27` usa `read_bounded(...)` (por defecto 64 MiB, `io_stream.py:8-18`; `settings.py:17`) + `build_header` v1 + `atomic_write_bytes`; `decryption_service.py:16-30` usa `read_bounded(limit=MAX_FILE_SIZE + 1024)` + `split_file`. Coincide con el hallazgo de la spec §3 (`:93-94`) y §«Estado real verificado» (`:40`).
- `[HALLAZGO CTO-V12-1 — BLOQUEANTE]` **El pipeline v2 no elimina el techo de tamaño: lo traslada de 64 MiB a 2 GiB.** `_encrypt_into` exige `total <= settings.STREAM_MAX_FILE_SIZE` (`streaming.py:98`) y `_materialize_chunks` aplica la misma cota (`:75`); en lectura, `validate_header_v2` rechaza `plaintext_len > STREAM_MAX_FILE_SIZE` (`format.py:200`). `settings.py:38-40` fija ese valor en `2 * 1024 ** 3` (2 GiB) por defecto, configurable por `BLACKVAULT_STREAM_MAX_FILE_SIZE`. **Reutilizar el pipeline tal cual hace que `Photos-1-005` (5.1 GiB) falle con `UnsupportedFormatError` incluso con disco suficiente** — exactamente el error engañoso que el incremento quiere suprimir. La spec afirma «cualquier tamaño» (§5.1 `:105`, §6.1 `:121`, §2 `:83`) pero sus CAs solo cubren 200 MiB y 1,3 GiB (§18 `:336-337`, §19.1 `:364-365`), ambos por debajo de 2 GiB: **la batería propuesta pasaría y el objetivo real seguiría fallando**. Véase §5.1.
- `[OBSERVADO]` **Guarda de espacio:** `folder_service.py:55-66` `_check_free_space` exige `free >= 2 * estimated + 64 * 1024 * 1024` y lanza `UnsupportedFormatError` tanto por `OSError` (fail-closed, `:63-64`) como por insuficiencia (`:65-66`). Es privada de `FolderService`; `[01]`/`[02]` no tienen guarda. `InsufficientSpaceError` **no existe** en `errors/exceptions.py` (`:8-129`): junto a `UnsupportedFormatError` (`:92-95`) solo hay `AuthenticationError` (`:84-87`) y `TruncatedFileError` como alias (`:129`).
- `[OBSERVADO]` **Formato v2 ya congelado y `entry_count` ya resuelto en código:** cabecera de 78 bytes derivada de `HEADER_V2_STRUCT` (`format.py:117-118`), `kind` validado (`:186`), `entry_count = 0` obligatorio para `kind = 0x01` (`streaming.py:81-91`, `format.py:204-205`), analizador separado (`format.py:213-230`), `peek_version` para enrutar sin degradar (`:233-242`). La decisión D-4 de la spec (`:490`) es, técnicamente, **confirmar lo ya implementado**, no un cambio nuevo.
- `[OBSERVADO]` **`[06]` materializa y `[07]` solo mira estructura:** `verification_service.py:17-25` lee `2 * STREAM_MAX_FILE_SIZE` (4 GiB) y llama a `verifier.verify_v2(data)`, que delega en `authenticate_stream_bytes` con `io.BytesIO(bytes(blob))` (`streaming.py:288-301`; `verifier.py:37-46`). `info_service.py:15-20` llama a `structural_check_v2` (`verifier.py:49-50`) y `file_info` **no recibe clave**. Coincide con la spec §3 (`:95-96`) y con el residual R-1 de `V11-SEC-FINAL-CLOSURE.md` §5, punto 3.
- `[OBSERVADO]` **Extensiones:** `output_path_for_encrypt` siempre añade `.enc` (`paths.py:29-31`) y `output_path_for_decrypt` solo recorta `.enc` (`:34-37`); las de carpeta usan `.bvault` y `_restored` (`:71-78`). El cambio de extensión exige tocar `files/paths.py`, como prevé la spec §10.2 (`:211`).
- `[OBSERVADO]` `AtomicWriter` crea el temporal en `__enter__` (`safe_write.py:25-31`): cualquier guarda de espacio debe ejecutarse **antes** de entrar en ese context manager. La spec lo exige en RF-V12-10 (`:181`) y RNF-V12-03 (`:193`).

Convenciones: `[PROPUESTA CTO]` = juicio de arquitectura de Nivel 2, **no aprobado**, a registrar en `DECISIONS.md` por el PM. `[COMPETE A SEGURIDAD]` = dictamen que este acta **no emite ni adelanta**. `[HALLAZGO CTO]` = incidencia técnica detectada. `[OBSERVADO]` = cita literal o estado real verificado. `[CANDIDATA A VERIFICAR EN FASE 2]` = tecnología no probada en este incremento. `[NO VERIFICADO]` = sin evidencia de ejecución.

> **Todo el contenido técnico siguiente es propuesta sujeta a validación del PM y a dictamen de Seguridad. Esta revisión no autoriza implementación, no conmuta barreras, no cierra ninguno de los puntos NS-1..NS-4, D-1..D-8, no sustituye la puerta operativa y no aprueba lo que compete a Seguridad. Ninguna biblioteca se declara verificada en este acto.**

---

## 1. Veredicto técnico

**VIABLE CON CONDICIONES.**

La reutilización del pipeline v2 es arquitectónicamente correcta: `encrypt_stream_to_file` y `decrypt_stream_to_file` ya son de **un solo sumidero** y `_authenticate_stream` ya es de **un solo reader**, por lo que basta con que los servicios entreguen un iterador y un temporal atómico. No se duplica criptografía, no se acumula payload, se conserva el analizador v1 separado y el formato SF-1..SF-5 queda intacto. Por tanto **NO VIABLE sería desproporcionado**.

No es **VIABLE** sin reservas porque subsiste una incidencia técnica bloqueante (`CTO-V12-1`), cuatro adaptaciones de contrato necesarias (`CTO-V12-2..5`) y porque la llave de cierre sigue en manos de Seguridad.

**Condiciones para viabilidad plena (ninguna satisfecha ni aprobada en este acta):**

- **Condición A — Resolver `CTO-V12-1`:** definir y dictaminar la cota de tamaño que permita el caso real de 5.1 GiB, o declarar explícitamente que el techo configurable de 2 GiB es parte del alcance y que `Photos-1-005` queda fuera salvo configuración. Compete a CTO/PM en lo operativo **y a Seguridad en lo criptográfico/DoS (C-03 de v1.1)**. Sin esto, la spec no cumple su propio objetivo (spec §2 `:83-87`).
- **Condición B — Extraer la guarda de espacio compartida** y retipar sus dos ramas como `InsufficientSpaceError`, conservando la fórmula por defecto ≈2× + 64 MiB (spec §8 RF-V12-12 `:183`, §18 CA-V12-11 `:346`, v1.1-8 `DECISIONS.md:43`, D-2 `DECISIONS.md:47`). El factor configurable es **COMPETE A SEGURIDAD (NS-2 / D-2)**; aquí solo se valida la feasibilidad estructural.
- **Condición C — Añadir la verificación streaming de `[06]`/`[07]`** reutilizando `_authenticate_stream`, sin segunda implementación de autenticidad (spec RNF-V12-08 `:198`, §13 `:262-263`, NS-4 `:307`).
- **Condición D — Ajustar rutas y enrutamiento v1/v2** en `files/paths.py` y en `[02]`, garantizando byte-a-byte el `.enc` v1 (spec RF-V12-06 `:177`, §10.4 `:233-241`). La extensión `.bvault` ya fue decidida por el CO (`DECISIONS.md:47`, punto 15); su congelación formal NS-3 sigue en Seguridad.
- **Condición E — Dictamen de Seguridad** sobre la extensión del pipeline a `[01]`/`[02]`, NS-1, NS-2, NS-3, NS-4 y la cota de la Condición A (spec §15.2 `:293-294`, §20 `:439`). Este acta **no lo emite**.
- **Condición F — Autorización operativa del CO/PM** y registro de D-1..D-8 en `DECISIONS.md`; la spec no la concede (spec §20 `:440`, D-5 `:491`). La prueba real sigue **PENDIENTE** por espacio físico (spec §19.3 `:407-413`; `df` actual ≈1.8 GiB, `DECISIONS.md:47`).

`[SUPUESTO]` Complejidad **media**: a diferencia de v1.1, no hay formato nuevo, manifiesto ni árbol que promover; el trabajo se concentra en adaptadores de servicios, una guarda compartida y un enrutamiento por versión. El factor de incertidumbre dominante sigue siendo el dictamen de Seguridad y el espacio físico, no la dificultad del reutilizado (spec §21 `:462-463`).

---

## 2. Arquitectura de los cambios propuestos

### 2.1 `[01] Encrypt File` — iterador, sin criptografía nueva

`[PROPUESTA CTO]` La capa de servicio deja `read_bounded` + `build_header` + `atomic_write_bytes` (`encryption_service.py:16-22`), pasa de v1 a v2 y delega en el mismo contrato que ya usa `[10]` (`folder_service.py:146-151`):

- **1ª pasada de metadatos:** `total = source.stat().st_size`, `count = max(1, ceil(total / chunk_size))`, sin leer el contenido. `chunk_size` = `settings.DEFAULT_CHUNK_SIZE` (1 MiB, `settings.py:32`), acotado por `MAX_CHUNK_SIZE` (64 MiB, `:33`). El caso vacío produce `count = 1` y un chunk vacío verificado (F-07; `streaming.py:69-71,164`).
- **Guarda de espacio** (§2.4) con `estimated = total`, **antes** de crear cualquier temporal.
- **2ª pasada:** generador de chunks alineados leídos del archivo (reutilizar `files/io_stream.py`, o el patrón `_iter_aligned_chunks` de `folder_service.py:69-78`) hacia `core.streaming.encrypt_stream_to_file(..., kind=KIND_FILE, entry_count=0)`. La función ya reserva nonces, serializa la cabecera de 78 bytes, escribe registros y el commit (`streaming.py:94-147`) y limpia el temporal si falla (`safe_write.py:82-85`).
- **Destino:** `output_path_for_encrypt` debe producir `.bvault` para v2 (spec §10.4 `:235`, D-1 ya decidida en `DECISIONS.md:47`). `[01]` no debe auto-convertir ni rechazar por tipo de contenido: **no se introduce sniffing** (spec §6.2 `:133`, §18 CA-V12-03 `:338`).

### 2.2 `[02] Decrypt File` — enrutamiento por versión

`[PROPUESTA CTO]` `decrypt_file` deja `read_bounded(limit=MAX_FILE_SIZE + 1024)` + `split_file` (`decryption_service.py:18-25`) y enruta con `peek_version` (`format.py:233-242`), ya usado por `[06]`/`[07]`:

- **v2 (`0x0002`, `kind = 0x01`):** comprobar espacio con `estimated = header.plaintext_len` leído de la cabecera (patrón `_iter_container_size`, `folder_service.py:81-85`) y llamar a `core.streaming.decrypt_stream_to_file(key.key, key.key_id, source, dest, overwrite=...)`. Esa función ya verifica todas las etiquetas y el commit antes de promover (`streaming.py:222-245,268-285`).
- **v1 (`0x0001`, `.enc`):** conservar **sin cambios** la ruta `read_bounded` + `split_file` + `aead.decrypt` + `atomic_write_bytes` (`decryption_service.py:18-25`) y el analizador separado (`format.py:60-108`). Sin degradación ni conversión (spec RF-V12-06 `:177`, CA-V12-07 `:342`).
- **Destino:** `output_path_for_decrypt` debe reconocer `.bvault` además de `.enc` (`paths.py:34-37`); véase `CTO-V12-5` para el riesgo de colisión de nombres con `[11]`.

### 2.3 `[06]` y `[07]` — verificación streaming, una sola autenticidad

`[PROPUESTA CTO]` Añadir un envoltorio delgado en `core/streaming.py`:

```
authenticate_stream_file(key, key_id, path) -> HeaderV2
    with open(path, "rb") as reader:
        return _authenticate_stream(key, key_id, reader, sink=None)
```

y en `verifier.py` un `verify_v2_stream(path, key, key_id) -> VerificationResultV2` que delegue en él. **No se reimplementa la autenticidad**: `_authenticate_stream` ya usa `StreamBodyReader` (`format.py:275-311`, lectura registro a registro, O(chunk_size)) y verifica etiquetas + commit con `sink=None`. Debe **no invocar `require_approval()`**, coherente con el residual R-3 de `V11-SEC-FINAL-CLOSURE.md` §5, punto 5, y con el propio docstring de `streaming.py:288-293`. Con esto se retiran el `read_bounded(4 GiB)` de `verification_service.py:19` y el `BytesIO` de `streaming.py:301` para el caso de archivo individual, cerrando el residual R-1 para v2 individual (spec §7.3 `:152`, NS-4 `:307`). **COMPETE A SEGURIDAD (NS-4):** este acta no lo aprueba.

Para `[07]`, `InfoService.file_info(source)` (`info_service.py:15`) **no recibe clave**: la opción de «verificación completa» (spec §7.3 `:153`, D-3 `:489`) exige propagar `KeyMaterial` desde `cli/commands/file_info.py` hasta el servicio y invocar `verify_v2_stream` antes de presentar campos como fiables. La alternativa «marcar como sin verificar» evita ese cambio de contrato. `CTO-V12-3` expone la restricción técnica; la elección final es D-3 (CTO/BA/Seguridad). En ambos casos: **cero contenido a la CLI y cero nonces/etiquetas/claves en logs** (spec §7.3 `:154`, RNF-V12-15 `:186`).

### 2.4 Guarda de espacio compartida y error nuevo

`[PROPUESTA CTO]` Extraer `_check_free_space` de `folder_service.py:55-66` a un helper compartido en la capa de archivos (p. ej. `files/space.py::ensure_free_space(destination, estimated, factor)`), con tres llamadores: `[01]`, `[02]`, `[10]`/`[11]`. Debe invocarse **antes** de `AtomicWriter.__enter__` (`safe_write.py:25-31`) y antes del `mkstemp` de `decrypt_folder` (`folder_service.py:169-173`). Contrato:

- Fórmula por defecto `free >= factor * estimated + 64 * 1024 * 1024`, con `factor = 2.0` (v1.1-8, `DECISIONS.md:43`; spec §8 RF-V12-12 `:183`). **Se conserva sin cambio.**
- `factor` configurable por entorno con mínimo 1.0: **COMPETE A SEGURIDAD (NS-2 / D-2, `DECISIONS.md:47`)**; no se fija ni se aprueba aquí.
- `OSError` al consultar `disk_usage` → fallo cerrado con la misma clase de espacio (spec §14.1 `:278`), no con `UnsupportedFormatError` como hoy (`folder_service.py:63-64`). Texto exacto y exposición de cifras: **COMPETE A SEGURIDAD (NS-1)**.
- Mensaje operativo con requerido, disponible, volumen y acción sugerida (spec §7.4 `:158`, CA-V12-10 `:345`), sin secretos ni detalles criptográficos (spec §15.1 `:289`).

### 2.5 Grafo de dependencias y regla dura

Se conserva `cli/ → services/ → {keys/, files/, integrity/, config/} → core/`, con `errors/` y `logging/` transversales (`V11-CTO-ARCHITECTURE.md` §2.3). **La CLI nunca importa criptografía ni `core/`** (spec §10.1 `:204`); los cambios propuestos no la relajan: el hook determinista de prueba sigue en la capa de servicios (`folder_service.py:3`), nunca en `core/`. La guarda de espacio vive en `files/` (usa `shutil.disk_usage`), no en `core/`.

---

## 3. Contratos de servicios propuestos

| Servicio | Antes (real) | Después (propuesto, no aprobado) | Precondición / garantía |
|---|---|---|---|
| `EncryptionService.encrypt_file` | `read_bounded` + `build_header` v1 + `atomic_write_bytes` (`encryption_service.py:16-22`) | `ensure_free_space(dest, total)` → iterador de chunks → `core.streaming.encrypt_stream_to_file(..., kind=KIND_FILE, entry_count=0)` | `total`/`count` de metadatos; sin payload en RAM; promoción solo tras tags + commit (`streaming.py:186-191`). |
| `DecryptionService.decrypt_file` | `read_bounded(MAX+1024)` + `split_file` (`:18-19`) | `peek_version` → rama v1 intacta **o** `ensure_free_space` + `core.streaming.decrypt_stream_to_file` | `key_id` verificado dentro de `_authenticate_stream` (`streaming.py:231-232`); sin salida parcial. |
| `VerificationService.verify_file` | `read_bounded(4 GiB)` + `verify_v2` (`:19-22`) | `verifier.verify_v2_stream(path, key.key, key.key_id)` → `authenticate_stream_file` | `valid=True` solo tras todas las etiquetas y el commit; sin contenido; sin barrera (R-3). |
| `InfoService.file_info` | `structural_check_v2` sin clave (`:17-20`) | verificación completa vía `verify_v2_stream` **o** etiqueta explícita «sin verificar» (D-3) | No presentar campos no autenticados como fiables; sin secretos en la salida. |
| `FolderService` | guarda privada + `[10]`/`[11]` (`:55-66,146-151,177-179`) | misma guarda compartida; **sin cambios funcionales** | Regresión obligatoria de CA-V12-04 (spec §6.1 `:127`, §18 `:339`). |
| `errors/exceptions.py` | `UnsupportedFormatError` (`:92-95`) | `InsufficientSpaceError(BlackVaultError)` como clase nueva y distinta | Mensaje y clasificación: **COMPETE A SEGURIDAD (NS-1)**. |

---

## 4. Manejo de errores

`[PROPUESTA CTO]` La nueva clase debe ser **subclase directa de `BlackVaultError`** (`exceptions.py:8-16`) y hermana de `UnsupportedFormatError` (`:92-95`), **no** un alias ni una subclase de `AuthenticationError` (`:84-87`, alias `TruncatedFileError` en `:129`). Eso preserva las tres distinciones exigidas por el CO (spec §2 `:85`, RF-V12-11 `:182`, §14.1 `:272-281`):

| Clase | Casos | Mensaje observable |
|---|---|---|
| `InsufficientSpaceError` (nueva) | `free < factor * estimated + 64 MiB`; imposibilidad de determinar `disk_usage` | Operativo: requerido, disponible, volumen, acción y «No se realizó ninguna operación» (spec §14.1 `:278`). Texto exacto: **Seguridad, NS-1**. |
| `UnsupportedFormatError` | versión/suite/`flags`/`kind` inválidos, `header_len` incoherente, `chunk_size = 0`, cotas excedidas —**incluida la cota de `CTO-V12-1` mientras no se resuelva**— | «Formato o cota no soportada; no se realizó ninguna operación.» (`exceptions.py:95`). |
| `AuthenticationError` | clave incorrecta, tag inválido, truncado, reordenamiento, duplicación, commit inválido/reutilizado, bytes añadidos | Uniforme (`exceptions.py:84-87`); `streaming.py:195-219,234-236` ya convierte manipulaciones del contador/AAD a esta clase (H-3, C-08). |

Reglas de diseño: (i) la guarda se lanza **antes** de cualquier temporal (spec RF-V12-10 `:181`); (ii) fallo cerrado si no se puede consultar el espacio (spec RNF-V12-03 `:193`); (iii) la nueva clase **no debe convertirse en oráculo** ni revelar secretos (spec §15.1 `:289`, §14.1 `:281` — dictamen de Seguridad); (iv) ninguna de las tres clases debe exponer claves, nonces ni etiquetas en hex/Base64 (spec CA-V12-13 `:348`). La uniformidad de autenticidad C-08 (`V11-SEC-FINAL-CLOSURE.md` §2.8) queda intacta.

---

## 5. Hallazgos técnicos de esta revisión

### 5.1 `[HALLAZGO CTO-V12-1 — DIMENSIONAL, BLOCKING]` Techo de 2 GiB en el pipeline reutilizado

Detalle: `streaming.py:98` y `format.py:200` imponen `STREAM_MAX_FILE_SIZE` (2 GiB por defecto, `settings.py:38-40`); la spec no lo menciona y sus pruebas no lo cruzan (§18 `:336-337`, §19.1 `:364-365`). Con el pipeline «tal cual», `Photos-1-005` es rechazado por **`UnsupportedFormatError`**, la misma clase que el incremento pretende sustituir para el error de espacio. Es un hallazgo de viabilidad, no de criptografía: el formato y las fijaciones no cambian, pero el **objetivo operativo** (spec §2 `:17` y `:83`) no se alcanza. Opciones a decidir (no se decide aquí): (a) elevar/parametrizar la cota como parte del diseño — competencia de Seguridad por C-03/v1.1-8 y del PM por Nivel 2; (b) acotar el alcance y documentar que >2 GiB requiere configuración explícita. En cualquier caso, el CA debe incluir un archivo **>2 GiB** para que la afirmación «cualquier tamaño» sea verificable.

### 5.2 `[HALLAZGO CTO-V12-2 — CONTRATO, NO BLOCKING]` `[06]` carece de variante streaming

No existe `authenticate_stream_file` ni `verify_v2_stream`: solo `authenticate_stream_bytes` (`streaming.py:288-301`) y `verify_v2(data)` (`verifier.py:37-46`), ambos sobre bytes. La solución del §2.3 es de ~5 líneas porque `_authenticate_stream` y `StreamBodyReader` ya son incrementales; **no implica una segunda implementación** (spec RNF-V12-08 `:198`). Debe conservarse la semántica de solo lectura sin barrera (R-3).

### 5.3 `[HALLAZGO CTO-V12-3 — CONTRATO, D-3]` `[07]` no tiene clave

`InfoService.file_info(source)` (`info_service.py:15`) no acepta `KeyMaterial`; la verificación completa exige cambiar la firma y el adaptador CLI. La alternativa «sin verificar» evita el cambio pero no cumple literalmente el requisito del CO (spec §7.3 `:153`). Restricción técnica para D-3; la decisión final es CTO/BA/Seguridad, no se adopta aquí.

### 5.4 `[HALLAZGO CTO-V12-4 — CONTRATO]` Guarda duplicada y error mal clasificado

Hoy la guarda es privada de `FolderService`; `[01]`/`[02]` no la invocan y el único mensaje de espacio es el de formato (`folder_service.py:65-66`). Extraerla a `files/space.py` evita dos implementaciones divergentes y hace efectiva la distinción de clases. La rama `OSError` debe pasar a `InsufficientSpaceError` (spec §14.1 `:278`), cambio que hoy sería una regresión de clasificación si se dejara como `UnsupportedFormatError`.

### 5.5 `[HALLAZGO CTO-V12-5 — NOMENCLATURA]` Colisión de destinos al compartir `.bvault`

`output_path_for_folder_decrypt` produce `<stem>_restored` (`paths.py:76-78`); `output_path_for_decrypt` produce `<stem>.dec` (`:34-37`). Si un archivo individual `x.bvault` y una carpeta `x.bvault` coexisten en el mismo directorio, el sufijo de carpeta `_restored` y el nuevo sufijo de archivo deben ser **distintos y deterministas** para que `[02]` y `[11]` no se sobrescriban. `[PROPUESTA CTO]` definir sufijo propio para archivo v2 (p. ej. `_file.dec` o equivalente) y registrarlo antes de Fase 3. Decisión Nivel 2 del PM con revisión CTO.

### 5.6 `[OBSERVACIÓN — YA RESUELTO EN CÓDIGO]` `entry_count = 0` para `kind = 0x01`

`streaming.py:89` y `format.py:204-205` ya lo exigen; no altera `header_len = 78` ni SF-1..SF-5. La spec D-4 (`:490`) es confirmación, no desarrollo nuevo. Su congelación formal sigue siendo NS-3 (Seguridad).

---

## 6. Riesgos

| # | Riesgo | Clasificación | Mitigación |
|---|---|---|---|
| R-1 | Techo de 2 GiB (`CTO-V12-1`) | Bloqueante, Nivel 2 + Seguridad | Resolver cota y añadir CA >2 GiB (§5.1). |
| R-2 | Factor < 2 reduce margen y puede fallar a mitad | **COMPETE A SEGURIDAD** (spec §16 R-2 `:314`) | Default 2.0 sin cambio; documentar que aun con 1.0 hacen falta ≈5.2 GiB (spec §8 RF-V12-13 `:184`). |
| R-3 | Materialización en `[06]`/R-1 de v1.1 | Confirmado (spec §16 R-3 `:315`) | `authenticate_stream_file` (§2.3), CA-V12-08 (`:343`). |
| R-4 | Confusión `.enc`/`.bvault` | Decidida por CO (`DECISIONS.md:47`); congelación NS-3 en Seguridad | Versión en cabecera manda; extensión es rótulo (spec §10.4 `:237-240`). |
| R-5 | Regresión de `[10]`/`[11]` y de la suite v1.1 (115 pruebas, 0 SKIP; `DECISIONS.md:44`) | Confirmado (spec §16 R-5 `:317`) | Regresión obligatoria en plan de pruebas; no tocar `core/` más que el envoltorio de §2.3. |
| R-6 | Error de espacio vuelto a enmascarar | Confirmado | Guarda compartida + clase nueva; CA-V12-10. |
| R-7 | Suposición de filtro por tipo | Confirmado | Sin sniffing; CA con ISO/ZIP/HEIC/MP4 (spec CA-V12-03 `:338`). |
| R-8 | Cambio del archivo fuente entre `stat` y lectura | Nuevo | `_encrypt_into` detecta `seen != count or running != total` (`streaming.py:137-138`) y limpia el temporal, pero clasifica como `UnsupportedFormatError`: mensaje engañoso. Valorar re-`stat` y clasificación con Seguridad/PM. |
| R-9 | Interrupción en operaciones largas | Recomendación | Progreso por chunks; `mkstemp` + `fsync` + `os.replace` + limpieza (`safe_write.py:53-85`). |
| R-10 | Fuga de secretos en logs | Confirmado | Sembrar nonce/tag y buscar en hex y Base64 (spec CA-V12-13 `:348`). |
| R-11 | Colisión de sufijos `[02]`/`[11]` | Nuevo (§5.5) | Sufijo determinista distinto, registrado en `DECISIONS.md`. |
| R-12 | Espacio físico real ≈1.8 GiB frente a 5.1 GiB | Bloqueante para P-V12-REAL | No inventar capacidad; P-V12-REAL queda PENDIENTE (spec §19.3 `:407-413`). |

---

## 7. Puntos que debe dictaminar Seguridad (este acta NO los aprueba)

1. **Extensión del pipeline v2 a `[01]`/`[02]`.** La aprobación de `V11-SEC-FINAL-CLOSURE.md` §1.2 cubre el formato y `[10]`/`[11]`; la spec §15.2 (`:293-294`) y §20 (`:439`) exigen dictamen nuevo. **Pendiente.**
2. **NS-1 — `InsufficientSpaceError` y su texto** (spec §14.1 `:281`, §15.4 `:304`): separación obligatoria por requisito del CO; texto, cifras expuestas y riesgo de oráculo los resuelve Seguridad.
3. **NS-2 / D-2 — factor configurable con mínimo 1.0** (spec §8 RF-V12-13 `:184`, §16 R-2 `:314`; `DECISIONS.md:47`): el CO registró la decisión **sujeta a dictamen**; Seguridad debe pronunciarse. Este acta solo confirma que el default ≈2× + 64 MiB se mantiene.
4. **NS-3 — extensión `.bvault` e `entry_count = 0`** (spec §15.4 `:306`, D-1/D-4 `:487,490`): D-1 ya decidida por el CO; la congelación del formato compete a Seguridad. No se aprueba aquí.
5. **NS-4 — verificación streaming en `[06]`/`[07]`** (spec §15.4 `:307`, §7.3 `:150-154`): diseño propuesto en §2.3; dictamen de Seguridad pendiente.
6. **Cota de tamaño de `CTO-V12-1`:** modificar `STREAM_MAX_FILE_SIZE` afecta a C-03/v1.1 (cotas con datos reales, `V11-SEC-FINAL-CLOSURE.md` §2.3) y a la decisión v1.1-8 (`DECISIONS.md:43`). **Requiere dictamen de Seguridad antes de cualquier cambio.**
7. **D-3 — comportamiento de `[07]`** (CTO/BA/Seguridad, spec `:489`): restricción técnica en §5.3; no se elige aquí.
8. **Invarianza de C-08:** cualquier clase o rama nueva debe mantener el mensaje uniforme de autenticidad (spec CA-V12-05 `:340`; `V11-SEC-FINAL-CLOSURE.md` §2.8). Corresponde a Seguridad confirmarlo.

Decisiones **no** delegadas a Seguridad y que este acta tampoco aprueba: D-5 (autorización de implementación, CO/PM, spec `:491`), D-6 (espacio para la prueba real, `:492`), D-7 (publicación, `:493`) y D-8 (multiplataforma, `:494`).

---

## 8. Cierre

Veredicto: **VIABLE CON CONDICIONES.** Reutilizar el pipeline v2 en archivos individuales es técnicamente sound: un único iterador, un único sumidero atómico, un único analizador v2 y lectura v1 sin degradación. No se duplica criptografía y el payload no se acumula en memoria. Las fijaciones SF-1..SF-5, la cabecera de 78 bytes, `kind = 0x01` y `entry_count = 0` ya están implementadas y no se proponen cambiar.

No es **VIABLE** pleno por `CTO-V12-1` (techo de 2 GiB que deja fuera el caso real), por las adaptaciones de contrato de §5.2-§5.5 y porque **todos los puntos de la §7 siguen abiertos**. En particular, este acta **no aprueba** la extensión a `[01]`/`[02]`, NS-1, NS-2, NS-3, NS-4 ni la cota de tamaño; no declara tecnología verificada; no cierra hallazgo ni condición alguna; no activa ni conmuta barreras; no autoriza implementación, pruebas ni publicación.

No se han programado, instalado ni modificado archivos de código, spec, actas previas, `DECISIONS.md` ni estado del producto. Único archivo escrito: el presente acta.

---

**Nota de alcance:** la afirmación «sin límite de 64 MiB» de la spec es correcta en sentido estricto, pero incompleta sin la Condición A: el límite operativo de la vía streaming es hoy `STREAM_MAX_FILE_SIZE` (2 GiB por defecto), no 64 MiB. Un acta de QA posterior debe medir RSS y hash con un archivo **>2 GiB** para que el requisito «cualquier tamaño» quede verificado y no solo afirmado.
