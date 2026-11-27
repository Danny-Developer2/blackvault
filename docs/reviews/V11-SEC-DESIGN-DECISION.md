# BLACKVAULT v1.1 — Dictamen de seguridad sobre el diseño corregido

**Documento:** `docs/reviews/V11-SEC-DESIGN-DECISION.md`
**Revisor:** Cybersecurity Engineer — Departamento de Ingeniería (Hermes)
**Fecha:** 2026-11-27
**Fase:** Puerta de Seguridad del incremento v1.1 (entre Fase 1b y Fase 2)
**Régimen:** **SOLO LECTURA.** No se ha programado, instalado, cifrado, descifrado ni ejecutado prueba alguna. No se han modificado la spec, el BRIEF, `DECISIONS.md`, el acta de formato ni las revisiones BA/CTO. Único archivo escrito: el presente acta.

**Documentos leídos íntegramente, sin modificar:**
- `docs/spec/BLACKVAULT-V1.1-SPEC.md` (604 líneas, reelaborada).
- `docs/reviews/SEC-FORMAT-REVIEW.md` (167 líneas; dictamen **APROBADO CON CONDICIONES**, F-01..F-12 y C-01..C-08).
- `docs/reviews/V11-CTO-ARCHITECTURE.md` (341 líneas; CTO-1..5).
- `docs/reviews/V11-BA-REVIEW.md` (186 líneas; BA-V11-01..10).
- `DECISIONS.md` puntos 9, 10 y 11 (§31-§34), además de §8, §26, §29, §39, §40.

**Convenciones:** `[OBSERVADO]` = cita literal o hecho leído. `[DICTAMEN]` = decisión de Seguridad emitida en esta acta. `[CORRECCIÓN OBLIGATORIA]` = cambio que el diseño debe incorporar en Fase 3 antes de fijar el formato. `[NO VERIFICADO]` = afirmación que no puede sostenerse con evidencia en esta acta.

---

## 1. Veredicto y decisión operativa

### 1.1 Veredicto

**IMPLEMENTACIÓN DE STREAMING APROBADA CON CONDICIONES.**

El diseño v1.1 reelaborado **ha disipado la duda criptográfica de diseño** que motivó el bloqueo del acta anterior: la construcción XOR propia ha sido sustituida por un patrón publicado, la clave del registro de cierre tiene dominio separado por HKDF, la semántica del registro es honesta, el AAD se construye desde bytes leídos, la cabecera y las cotas se validan antes de cualquier bucle y la batería adversarial tiene una secuenciación alcanzable. No se identifica ninguna falla criptográfica demostrada que invalide el esquema corregido.

La aprobación es **condicionada** porque subsisten doce (12) elementos abiertos —cinco hallazgos F y siete condiciones C, con solapamiento— que **no son de diseño sino de evidencia, registro o aprobación**: no existe batería adversarial ejecutada, no existe biblioteca verificada, no existen cotas validadas con datos reales, no existe código que revisar, no existe confirmación documentada de indistinguibilidad de errores y no existe aprobación del CO (F1-05). Conforme a la regla «si hay duda criptográfica, bloquear streaming», la duda de *diseño* ya no existe; la duda de *evidencia* impide levantar la barra completa.

### 1.2 Decisión operativa

**`core/streaming.py` continúa sin funcionalidad y sin invocación desde CLI, servicio ni prueba** mientras permanezca abierta cualquiera de las condiciones listadas en §6. CA-07 y la prueba 9 siguen en SKIP. La batería de referencia desechable de Fase 2 es la única actividad que puede anticiparse, y debe hacerse **fuera del producto**, sin activar el módulo, conforme a CTO-3.

Este dictamen **no sustituye** la puerta F1-05 del CO, ni la verificación de bibliotecas, ni las decisiones de producto v1.1-2..8.

### 1.3 Resultado del cierre formal

| Ámbito | Cerradas | Abiertas |
|---|---|---|
| Hallazgos F-01..F-12 | **7** (F-01, F-02, F-06, F-08, F-09, F-10, F-11) | **5** (F-03, F-04, F-05, F-07, F-12) |
| Condiciones C-01..C-08 | **1** (C-02) | **7** (C-01, C-03, C-04, C-05, C-06, C-07, C-08) |

Los cierres de esta acta son **cierres de diseño**: significan «la regla correcta ya está escrita en la spec y es criptográficamente aceptable». No significan «la regla ya se cumple en código» ni «ya se ha probado». Donde el hallazgo exigía evidencia por su propia redacción, se mantiene ABIERTO aunque la spec contenga la propuesta de remediación.

---

## 2. Correcciones obligatorias que este dictamen impone al diseño

### 2.1 División de bits del nonce — `[DICTAMEN]` `[CORRECCIÓN OBLIGATORIA]`

**CONFIRMADA la división 32 bits aleatorios + 64 bits de contador = 96 bits = 12 bytes**, coherente con `nonce_len = 12` y con `NONCE_LEN = 12` de `core/aead.py:11`. La alternativa 64+64 queda **definitivamente retirada**: daría un IV de 128 bits (16 bytes) incompatible con el formato (CTO-1). La forma `base XOR (0||i)` queda prohibida. CTO-1 queda resuelto.

**Pero la formulación actual de la spec y del CTO es incompleta y debe corregirse en Fase 3.** `[OBSERVADO]` CTO §4.3 escribe `IV_i = R || uint64_be(i)` con «R aleatorio del SO, **por operación**; i = 0..N-1», es decir, contador **reiniciado en cada operación**. Bajo esa formulación la cota birthday citada por `SEC-FORMAT-REVIEW.md` §3(a) —`q²/2^97`, calculada para el esquema XOR donde la base era aleatoria de 96 bits— **ya no es aplicable**: con `R` de solo 32 bits por operación, dos chunks de dos operaciones distintas con la misma clave colisionan si `R_A = R_B` y el índice coincide, con probabilidad `2^-32` por par; el orden es `q²/2^33`. Con `q = 2^16` operaciones la esperanza de colisión es ≈0,25. Esto es inaceptable para un contenedor de 708 archivos con clave compartida.

Corrección obligatoria: **el campo contador de 64 bits debe ser global y monótono por clave, nunca reiniciado por operación**. El prefijo `R` de 32 bits queda como defensa en profundidad, no como fuente principal de unicidad. Con contador global, `IV` es único mientras el contador no se repita, y la cota relevante pasa a ser estrictamente la de invocaciones por clave.

### 2.2 Presupuesto de invocaciones por clave — `[DICTAMEN]`

El presupuesto efectivo es **2^32 invocaciones AES-GCM por clave**, no 2^64: aunque el campo contador tiene 64 bits, el límite de GCM citado en F-04 (`SEC-FORMAT-REVIEW.md` §4) y la composición con §8.2.1 fijan `min(2^64, 2^32) = 2^32`. La rotación debe dispararse **antes** de alcanzarlo, con margen. La invocación del registro de cierre se contabiliza en el presupuesto de la clave que use; si se emplea `K_commit` derivada (C-02), esa clave se contabiliza por separado y la separación queda documentada.

La reserva debe ser **atómica y crash-safe**: el rango de contadores se reserva antes del primer chunk y se persiste con `fsync`; si el proceso muere tras reservar, **el rango se consume y nunca se reutiliza** (dirección segura del fallo, CTO §4.7.3); dos reservadores concurrentes deben serializarse o fallar rápido, nunca asignar el mismo rango. El número de archivos por clave también se acota. Esta mecánica es la que permanece bajo F-04/C-01 y debe probarse en C-04.

### 2.3 Fórmula del commit — `[DICTAMEN]`

`PRK` = clave maestra (nunca `key_id`); `K_commit = HKDF-Expand(PRK, "BLACKVAULT/COMMIT/v1" || key_id || H_stream, 32)`. `key_id` aparece como **contexto público** dentro de `info`, jamás como material de clave. Uso exclusivo de `K_commit`: `commit_tag`. `M_commit = "BVCMIT01" || H_stream || uint64_be(chunk_count) || tag_N-1`. La disponibilidad real de HKDF-Expand en la versión fijada se comprueba en C-05 y su uso en C-06; ninguna de las dos cosas está hecha.

### 2.4 Otras fijaciones de diseño — `[DICTAMEN]`

- `header_len = 78` bytes, derivado de la única función de serialización canónica de `integrity/format.py` (CTO-2). Comprobación aritmética de §12: 8+2+1+1+1+16+1+12+4+8+4+8+8+4 = 78. **No se admite el literal 69**. Inicialmente comprobado en Fase 3 con revisión criptográfica.
- El manifiesto viaja **dentro del flujo de chunks**, nunca en `metadata` (`metadata_len = 0`).
- El contador global de §2.1, la fórmula de §2.3 y el valor 78 de §2.4 deben quedar escritos en el formato congelado de Fase 3. Si Fase 3 cambiara cualquiera de ellos, se **reabre este dictamen** antes de escribir código.

---

## 3. Dictamen expreso sobre los nueve puntos encargados

### 3.1 Nonce (F-01, F-04, C-01, CTO-1)

Coberto en §2.1 y §2.2. Confirmada la división 32+64; corregida la obligatoriedad de contador global; fijado el presupuesto en 2^32; especificada la reserva atómica crash-safe y la quema de rangos. **F-01 se cierra en diseño. F-04 y C-01 permanecen abiertas** porque la mecánica de reserva/rotación no está ni implementada ni probada y la decisión v1.1-2 no está registrada.

### 3.2 Commit (F-02, F-08, C-02)

HKDF con dominio separado, desde la clave maestra, nunca desde `key_id`, uso exclusivo para `commit_tag` (§2.3). Semántica **honesta**: «prueba de completitud de la secuencia de chunks», que vincula `chunk_count`, `tag_N-1` y `H_stream`. **No es key commitment**: AES-256-GCM no es un AEAD comprometido y este diseño no afirma lo contrario. **F-02 y F-08 se cierran; C-02 se cierra en diseño.** La verificación de la primitiva queda en C-05 y la revisión de su uso en C-06.

### 3.3 AAD canónico (F-10)

`AAD_i = "BVCHNK01" || H_stream || uint64_be(i) || uint32_be(clen_i)`; `M_commit = "BVCMIT01" || ...`; `AAD_single` = cabecera completa. `H_stream` es copia **byte a byte de la cabecera leída**, jamás re-serialización de campos interpretados, y se compara la serialización esperada antes de usar cualquier campo para control de flujo. Prefijos de dominio distintos entre sí y del magic `BLACKVLT`. `[OBSERVADO]` el precedente ya existe en `integrity/format.py:36` (`raw` usado como AAD, no regenerado). **F-10 se cierra en diseño; C-06 sigue abierta** porque la revisión de código no puede hacerse sin código.

### 3.4 Cotas (F-05, F-06, C-03, CTO-2, BA-V11-07)

`chunk_size` y `MAX_CHUNK_SIZE` definidos y validados; `MAX_FILE_SIZE` configurable con valor de prueba **≥ 1,3 GB + margen**; comprobación de espacio libre ≈2× el volumen más margen antes de crear temporales; `MAX_ENTRIES` y longitud máxima de ruta **a fijar en Fase 3** (decisión v1.1-8, pendiente); validación temprana de todas las cotas antes de cualquier bucle o asignación; `header_len` derivado (78 bytes). **F-06 se cierra en diseño. F-05 y C-03 permanecen abiertas**: no hay medición real de espacio, no hay verificación de limpieza de temporales y el valor por defecto de `MAX_FILE_SIZE` no está decidido.

### 3.5 Batería adversarial resecuenciada (F-03, C-04, CTO-3)

La secuenciación corregida es **alcanzable y técnicamente sound**: `SEC-FORMAT-REVIEW.md` §4 exigía ejecutar la batería antes de la implementación, pero los casos P-14..P-35 son de extremo a extremo y requieren `core/streaming.py`; el CTO demostró que el orden literal era inalcanzable (CTO-3). La solución adoptada —implementación de referencia desechable **fuera del producto**, sin activar el módulo ni invocar la CLI en Fase 2, y **revalidación con el código del producto en Fase 4 con puerta de reapertura**— resuelve la contradicción. `[DICTAMEN]` se aprueba la secuenciación. **F-03 y C-04 permanecen ABERTAS**: no existe acta de QA, ningún caso se ha ejecutado y CA-07/prueba 9 siguen en SKIP. La batería de referencia **no cierra C-04 por sí sola**; es evidencia de diseño, no de producto.

### 3.6 Concurrencia, instantánea, re-stat, aborto y promoción atómica (CTO-4)

La spec recoge la instantánea (ruta relativa, tamaño, `mtime_ns`, `(device, inode)`), el `re-stat` antes de cada lectura, el aborto sin salida con mensaje uniforme ante cualquier diferencia, el directorio de preparación, la promoción **solo con destino inexistente**, el rechazo por defecto si el destino existe, la confirmación explícita con ventana documentada para la vía no atómica, el `fsync` de directorio antes y después del renombrado, y `AtomicTreeWriter` separado de `AtomicWriter`. `CA-V11-14` y P-37/P-38 son los criterios y pruebas dedicados. `[DICTAMEN]` la mitigación es suficiente **en diseño**. Sigue pendiente la decisión operativa del PM (CTO-4), la verificación real de las API de bloqueo por SO (CTO §4.7.1, CANDIDATA A VERIFICAR EN FASE 2) y la evidencia de crash-consistency; por ello C-07 y C-04 permanecen abiertas.

### 3.7 Clasificación de mensajes (C-08, BA-V11-06)

La tabla §14.1 distingue tres clases: **formato/cota** → mensaje operativo e identificable; **autenticidad/integridad** → mensaje uniforme e indistinguible entre clave incorrecta, etiqueta inválida, truncado, reordenamiento, duplicación, inserción, bytes añadidos, `commit_tag` inválido, manifiesto manipulado y cambio concurrente; **estado del producto** → mensaje operativo documentado. Ninguna clase filtra secretos (RNF-17). `[DICTAMEN]` la clasificación es correcta y resuelve la contradicción BA-V11-06 entre CA-V11-08 y RF-36. **Pero C-08 permanece ABIERTA**: la tabla es una regla, no la confirmación documentada exigida. Además `[OBSERVADO]` CTO §6 advierte que `flags = 0x01` produce `StreamingNotApprovedError` con mensaje propio (`format.py:66-79`), distinto del genérico, y que el propio spec §14.1 deja el mensaje de «streaming no aprobado» «a revisión de Seguridad, sin cerrar». Esa revisión se emite aquí en el sentido de **no cerrar** C-08 hasta demostrar indistinguibilidad dentro de la clase de autenticidad.

### 3.8 Compatibilidad v1/v2 (CTO-5, BA-V11-03)

`version = 0x0002` para ambos modos nuevos (archivo grande y contenedor de carpeta); `.enc` v1 (`0x0001`) se lee con **analizador separado**, sin degradación y **sin auto-conversión**; cualquier otra versión se rechaza con mensaje operativo. `CA-V11-12` y P-36 son criterio y prueba dedicados, con exigencia de hash y bytes intactos del archivo v1. `[DICTAMEN]` CTO-5 queda resuelto **en diseño**. La evidencia (P-36) no existe, por lo que la compatibilidad no se da por verificada; queda cubierta por C-04/C-06.

### 3.9 Path traversal en manifiesto autenticado

La spec §7.2 y RF-30 exigen rutas relativas, separador `/`, UTF-8 normalizado, sin `.` ni `..`, sin raíz ni prefijo de unidad, sin barras iniciales, con rechazo de enlaces simbólicos y tipos no regulares; **en restauración se re-validan las rutas contra el destino incluso si el manifiesto está autenticado**, porque un atacante con la clave podría fabricar un `.bvault` con rutas `../`. `[DICTAMEN]` la re-validación es obligatoria y no puede sustituirse por la autenticidad del manifiesto: integridad y seguridad de ruta son propiedades distintas. P-31 y la decisión v1.1-5 (aún pendiente) cubren el caso. Diseño aceptado; verificación pendiente en C-04/C-06.

---

## 4. Cierre formal de hallazgos F-01 a F-12

| ID | Sev | Estado | Evidencia documental y argumento |
|---|---|---|---|
| **F-01** | ALTO | **CERRADO** (diseño) | Spec §10.3, RF-31 y Anexo A F-01 sustituyen la XOR propia por NIST SP 800-38D §8.2.1; 32+64 = 96 bits = `nonce_len` 12; 64+64 retirada (CTO-1). Esta acta fija la división y añade el requisito de contador global (§2.1). La propiedad en ejecución se vigila bajo C-01/C-04. |
| **F-02** | ALTO | **CERRADO** (diseño) | RF-32, §12 y Anexo A F-02: `K_commit` por HKDF con dominio separado desde la clave maestra, **nunca desde `key_id`**, uso exclusivo. Fórmula fijada en §2.3. API/primitiva en C-05 y uso en C-06. |
| **F-03** | ALTO | **ABIERTO** | CTO-3 resecuencia la batería (spec §19.4, §20), pero **no hay acta de ejecución**; `[NO VERIFICADO]` ningún caso adversarial se ha ejecutado; CA-07 y prueba 9 en SKIP. Requiere acta de referencia de Fase 2 y revalidación de producto en Fase 4. |
| **F-04** | MEDIO | **ABIERTO** | El presupuesto de 2^32 está declarado, pero la mecánica crítica —contador global, reserva atómica crash-safe, quema de rangos, rotación anticipada, concurrencia— no está cerrada ni probada; CTO §4.7.3 la califica como «la parte crítica y debe probarse en C-04». Decisión v1.1-2 pendiente en `DECISIONS.md`. C-01 sigue abierta. |
| **F-05** | MEDIO | **ABIERTO** | RNF-15, P-34 y Anexo A F-05 documentan espacio ≈2× + margen y `MAX_FILE_SIZE` configurable, pero no hay medición real, no hay verificación de limpieza de temporales y la decisión v1.1-8 (valor por defecto) está pendiente. C-03 abierta. |
| **F-06** | MEDIO | **CERRADO** (diseño) | RF-34, §10.3, §12 y CTO-2: validación temprana de `1 <= chunk_size <= MAX_CHUNK_SIZE`, `plaintext_len`, `N == ceil(...)`, `chunk_count == N`, `header_len == 78` derivado del serializador y `metadata_len == 0`, antes de bucles o asignaciones. Los valores numéricos finales quedan en C-03/Fase 3; la regla de validación está cerrada. |
| **F-07** | MEDIO | **ABIERTO** | RF-35 prohíbe retornos anticipados y P-25 define la prueba del archivo vacío, pero la remediación del hallazgo **exige la prueba misma**; sin ejecución no puede afirmarse que no existe el atajo. C-04 abierta. |
| **F-08** | BAJO | **CERRADO** | §10.3, §15.1 y Anexo A F-08 renombran el artefacto a «prueba de completitud de la secuencia de chunks» y declaran expresamente que **no** compromete la clave; AES-256-GCM no es AEAD comprometido. Semántica sin ambigüedad. |
| **F-09** | BAJO | **CERRADO** (diseño) | RF-33, §14.1 y Anexo A F-09: comparación estricta de `flags`, rechazo de bits reservados como formato no soportado con mensaje operativo, sin degradación; campo `kind` separado para no sobrecargar `flags`. La indistinguibilidad del mensaje de «streaming no aprobado» se remite a C-08, no a este hallazgo. |
| **F-10** | BAJO | **CERRADO** (diseño) | §10.3, §12, RF-27 y Anexo A F-10: `H_stream` byte a byte de la cabecera leída en `AAD_i` y `M_commit`, con prefijos de dominio separados y comparación previa de la serialización canónica. Precedente en `format.py:36`. Revisión de código en C-06. |
| **F-11** | BAJO | **CERRADO** (diseño) | RF-25/RF-37, §7.1 y §12: el umbral solo enruta en cifrado; en descifrado el modo se decide por `flags` autenticado, `kind` y `header_len`; `0x0002` en ambos modos nuevos y v1 con analizador separado. CTO-5 resuelto en diseño; evidencia en P-36/C-04. |
| **F-12** | MEDIO | **ABIERTO** | `[OBSERVADO]` spec §11 y CTO §5: **ninguna biblioteca está verificada**; un `import` existente en `core/aead.py` no es verificación; no hay venv, versión fijada ni prueba mínima registrada. C-05 abierta. Este acta no aprueba biblioteca alguna. |

**Cobertura:** 12/12 hallazgos con dictamen explícito; 7 cerrados de diseño, 5 abiertos por evidencia/registro.

---

## 5. Cierre formal de condiciones C-01 a C-08

| ID | Estado | Evidencia documental y argumento |
|---|---|---|
| **C-01** | **ABIERTA** | Exige F-01 y F-04 cerrados y construcción publicada o argumento formal firmado. F-01 cerrado, pero **F-04 abierto**: contador global/crash-safe sin implementar ni probar, y decisión v1.1-2 sin registrar. Además §2.1 impone una corrección de formato que Fase 3 debe incorporar antes de congelar. |
| **C-02** | **CERRADA** (diseño) | F-02 cerrado y CTO §4.5/spec RF-32 adoptan HKDF con dominio separado desde la clave maestra, nunca desde `key_id`. Fórmula fijada en §2.3 de esta acta. La disponibilidad real de HKDF-Expand es C-05 y su revisión es C-06; ninguna de las dos forma parte del texto de C-02. |
| **C-03** | **ABIERTA** | Exige cotas validadas con **datos reales**, espacio, limpieza y `chunk_size >= 1` verificados. F-05 abierta; sin medición, sin decisión v1.1-8, sin ejecución de P-24/P-34. |
| **C-04** | **ABIERTA** | Exige batería adversarial **ejecutada con evidencia**. Ningún caso ejecutado; F-03 y F-07 abiertas; la batería de referencia de Fase 2 no se ha diseñado como acta ni se ha ejecutado; la revalidación de Fase 4 está por venir. |
| **C-05** | **ABIERTA** | Exige C1 cerrada: biblioteca AES-GCM verificada en venv con versión fijada y prueba mínima registrada. F-12 abierta; no se creó venv ni se instaló nada. |
| **C-06** | **ABIERTA** | Exige **revisión de código** del parseo canónico, AAD desde bytes leídos, máscara de `flags`, ausencia de re-salida antes de verificar y errores uniformes. Las reglas de diseño están escritas, pero no hay código v1.1 que revisar; el mensaje propio de `StreamingNotApprovedError` de `format.py:66-79` sigue sin reconciliar con C-08. |
| **C-07** | **ABIERTA** | Exige decisiones registradas en `DECISIONS.md`, limitación documentada en `BLOCKERS.md`/README y aprobación del CO (F1-05/C5). `[OBSERVADO]` `DECISIONS.md` solo registra los puntos 9, 10 y 11; v1.1-2..8 siguen pendientes; F1-05 no concedida. La decisión B1 (punto 10) está cerrada, pero no agota esta condición. |
| **C-08** | **ABIERTA** | Exige **confirmación documentada** de indistinguibilidad de error. Existe la tabla §14.1, pero no el acta de confirmación; el mensaje de «streaming no aprobado» queda expresamente «a revisión de Seguridad, sin cerrar» en la propia spec §14.1, y CTO §6 detecta un mensaje propio de versión y de streaming no aprobado en `format.py:66-79`. Revisión emitida en §3.7: no se cierra. |

---

## 6. Condiciones que aún bloquean código

Ordenadas por dependencia. **Ninguna se da por cumplida.**

1. **Corrección de formato de Fase 3 (bloqueante, nueva):** escribir el contador global monótono por clave (§2.1), la fórmula HKDF de §2.3 y `header_len = 78` derivado (§2.4) en el formato congelado. Si cambia, se reabre este dictamen.
2. **C-01 / F-04:** contador persistente global, reserva atómica crash-safe, quema de rangos, rotación antes de 2^32, acotación de archivos por clave y política de concurrencia, registrados en `DECISIONS.md` (v1.1-2).
3. **C-03 / F-05:** valores finales de `chunk_size`, `MAX_CHUNK_SIZE`, `MAX_FILE_SIZE`, `MAX_CHUNK_COUNT`, `MAX_ENTRIES` y longitud máxima de ruta validados con datos reales; comprobación de espacio ≈2× + margen y verificación de limpieza de temporales (v1.1-8).
4. **C-04 / F-03 / F-07:** acta de la batería de referencia desechable de Fase 2 (sin activar `core/streaming.py`) y revalidación en Fase 4 con puerta de reapertura; incluye P-25 (archivo vacío), P-30 (hook determinista), P-36 (v1/v2), P-37/P-38 (crash-consistency) y P-31 (traversal).
5. **C-05 / F-12:** verificación real de la biblioteca AES-GCM (y de HKDF-Expand) en venv con versión fijada, prueba mínima de ida y vuelta y de fallo de autenticación, con registro de versión, comando, salida y SO. Ninguna biblioteca queda aprobada por esta acta.
6. **C-06:** revisión de código del parseo canónico, AAD desde bytes leídos, máscara de `flags`, sin re-salida antes de verificar y errores uniformes.
7. **C-08:** acta de confirmación de indistinguibilidad de la clase de autenticidad, incluida la resolución del mensaje propio de `StreamingNotApprovedError`.
8. **C-07:** registro de las decisiones v1.1-2..8, documentación de limitaciones y **puerta F1-05** del CO (competencia del CO, no de Seguridad).
9. **Decisión operativa del PM sobre CTO-4** (destino existente / `AtomicTreeWriter`) y verificación real de las API de bloqueo por SO.

Mientras cualquiera de estas permanezca sin cerrar: `core/streaming.py` sin funcionalidad, sin invocación desde CLI, servicio ni prueba; CA-07 y prueba 9 en SKIP; sin instalación de dependencias ni ejecución de la batería de producto.

---

## 7. Modelo STRIDE del diseño corregido

Las nueve amenazas del `SEC-FORMAT-REVIEW.md` §2 se mantienen y se amplían con las del modo carpeta (spec §15.1) y los controles del diseño v1.1. El estado «Diseño» significa que el control está escrito; «Evidencia» significa que requiere C-04/C-05/C-06 y no está probado.

| # | Amenaza del diseño v1.1 | STRIDE | Control en el diseño corregido | Estado |
|---|---|---|---|---|
| 1 | Manipulación de cabecera o cuerpo | Tampering | Cabecera completa como AAD byte a byte; versión, suite, `flags`, `kind` y `header_len` validados antes de la primitiva; `H_stream` desde bytes leídos (F-10). | Diseño cerrado; revisión en C-06 |
| 2 | Clave incorrecta | Spoofing / Tampering | Mensaje uniforme de autenticidad, sin causa exacta ni secretos (§14.1, RF-36). | Diseño cerrado; evidencia en C-08/C-04 |
| 3 | Truncado de chunk, de commit o a mitad de chunk | Tampering | `plaintext_len` y `chunk_count` autenticados; commit que enlaza `tag_N-1`; verificación de bytes finales. | Evidencia pendiente (C-04) |
| 4 | Reordenamiento de chunks | Tampering | `i` en `AAD_i` y en el nonce; parseo exige `i == indice_esperado`. | Evidencia pendiente (C-04) |
| 5 | Duplicación, inserción o injerto de chunk de otro archivo | Tampering | `chunk_count`, `plaintext_len` y `H_stream` (con nonce por operación) en cada `AAD_i` y en `M_commit`. | Diseño cerrado; evidencia en C-04 |
| 6 | Reutilización de nonce / agotamiento del presupuesto GCM | Tampering / Information Disclosure | Patrón NIST §8.2.1 32+64, **contador global monótono por clave**, reserva atómica crash-safe, quema de rangos, rotación a 2^32 (§2.1, §2.2). | **Corrección obligatoria; F-04/C-01 abiertos** |
| 7 | Archivos grandes / DoS por cotas y disco | DoS | Validación temprana de cotas, `MAX_FILE_SIZE` configurable, espacio ≈2× + margen, `MAX_ENTRIES`, sin retorno antes de verificar. | F-06 cerrado; **F-05/C-03 abiertos** |
| 8 | Salida incompleta o huérfana | Tampering / DoS | Verificación de todas las etiquetas y del commit antes de promover; temporal en el mismo directorio; limpieza; `AtomicTreeWriter`. | Diseño cerrado; evidencia en C-04/C-07 |
| 9 | Exposición de claves, nonces o etiquetas en logs | Information Disclosure | RNF-17, RF-36, tabla §14.1; detección con valores sembrados en hex/Base64 (CA-V11-05); permisos 0600/ACL y clave nunca dentro del archivo. | Diseño cerrado; limitación Windows registrada (`DECISIONS.md` §40) |
| 10 | Atajo en archivo vacío (longitud cero sin verificar tag) | Tampering | RF-35: sin retorno anticipado; `tag_0` y `commit_tag` verificados con `N = 1`, `clen_0 = 0`; P-25. | **F-07 abierto** (evidencia) |
| 11 | Falsa expectativa de key commitment | Tampering / Repudio | Semántica renombrada a completitud de secuencia; AES-256-GCM no se presenta como AEAD comprometido (F-08). | Cerrado |
| 12 | Ambigüedad de versión / `flags` y pérdida de lectura v1 | Tampering / Repudio | `0x0002` en ambos modos nuevos; analizador separado para `0x0001`, sin degradación ni auto-conversión; máscara estricta de `flags`. | Diseño cerrado (CTO-5); evidencia en C-04 |
| 13 | Fuga de nombres, rutas y estructura del directorio | Information Disclosure | B1: manifiesto cifrado y autenticado **dentro del flujo de chunks**, `metadata_len = 0`; nombres y árbol no viajan en claro. | Diseño cerrado; evidencia en C-04 |
| 14 | Escape del destino por rutas `../` en manifiesto autenticado | Elevation of privilege / Tampering | Rutas relativas canónicas y **re-validación en restauración aunque el manifiesto esté autenticado** (RF-30); rechazo de enlaces y tipos no regulares. | Diseño cerrado; P-31 en C-04 |
| 15 | Borrado, renombrado o modificación concurrente de fuentes | Tampering / Repudio | Instantánea con `mtime_ns` y `(device, inode)`, `re-stat` antes de leer, aborto sin salida y mensaje uniforme; hook determinista P-30. | Diseño cerrado; evidencia en C-04 |
| 16 | Árbol parcial visible por crash durante la promoción | Denial of service / Tampering | Directorio de preparación privado, promoción atómica **solo con destino inexistente**, `fsync` de directorio, rechazo por defecto si el destino existe, P-37/P-38. | Diseño cerrado; **decisión PM y evidencia pendientes** |
| 17 | Concurrencia de escritores sobre la misma salida | Denial of service | Un escritor por salida con bloqueo exclusivo, fail-fast sin cola, liberación tras `commit` o limpieza. | Propuesta CTO §4.7.1; API a verificar en Fase 2 |
| 18 | Rechazo por cota que deje temporales o salida parcial | Denial of service | Validación antes de bucles, comprobación de espacio previa, limpieza obligatoria, inspección antes/después (CA-V11-04, P-34). | **F-05 abierta** |

---

## 8. Declaración de no ejecución y no aprobación

Se declara expresamente que, en la elaboración de esta acta, **no se han ejecutado pruebas criptográficas, de integridad, de rendimiento, de crash-consistency ni de penetración; no se ha creado entorno virtual, instalado dependencia, cifrado ni descifrado archivo alguno, ni verificado biblioteca alguna.** El análisis es exclusivamente documental, algebraico y de trazabilidad sobre los textos citados. `core/streaming.py` no ha sido invocado ni modificado.

**Este acta no aprueba implementación plena ni tecnología alguna.** El veredicto «APROBADA CON CONDICIONES» significa únicamente que el **diseño corregido es una base criptográficamente aceptable** para avanzar hacia la implementación; **no autoriza escribir código** mientras subsistan las condiciones de §6, no declara superados CA-07, CA-09 ni la prueba 9, no cierra F-03, F-04, F-05, F-07, F-12 ni C-01, C-03, C-04, C-05, C-06, C-07, C-08, y **no sustituye la aprobación explícita del CO (F1-05)** ni la puerta de verificación de bibliotecas.

---

## 9. Cierre

**Veredicto: IMPLEMENTACIÓN DE STREAMING APROBADA CON CONDICIONES.** El diseño v1.1 ya no contiene la duda criptográfica de diseño que bloqueó el acta de formato: nonce publicado y corregido, commit con dominio separado y semántica honesta, AAD desde bytes leídos, cotas con validación temprana y `header_len` derivado, batería resecuenciada de forma alcanzable, promoción atómica con destino inexistente, compatibilidad v1/v2 sin degradación y re-validación de rutas. Se cierran formalmente F-01, F-02, F-06, F-08, F-09, F-10 y F-11, y la condición C-02.

Permanecen abiertos F-03, F-04, F-05, F-07 y F-12 y las condiciones C-01, C-03, C-04, C-05, C-06, C-07 y C-08, todos ellos por ausencia de evidencia, de decisión registrada o de aprobación, no por defecto de diseño. Se impone además una corrección obligatoria de formato en Fase 3: contador global monótono por clave, fórmula HKDF fijada y `header_len = 78` derivado. Si Fase 3 modifica cualquiera de esos tres extremos, este dictamen se reabre automáticamente.

No se han programado, instalado ni modificado archivos de código, spec v1.0, BRIEF, actas de revisión ni `DECISIONS.md`. Único archivo escrito: el presente acta.
