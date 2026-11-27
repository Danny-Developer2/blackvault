# BLACKVAULT — Revisión de seguridad del formato criptográfico (Fase 2)

**Documento:** `docs/reviews/SEC-FORMAT-REVIEW.md`
**Revisor:** Cybersecurity Engineer — Departamento de Ingeniería (Hermes)
**Fecha:** 2026-11-27
**Fase:** 2/4 — auditoría de diseño criptográfico
**Régimen:** SOLO LECTURA. No se ha programado, modificado ni aprobado implementación alguna. Único archivo escrito: el presente acta.
**Alcance revisado:**
- `docs/design/F2-STREAMING-FORMAT.md` (leído íntegramente, 360 líneas).
- `docs/spec/BLACKVAULT-SPEC.md` §15.1 (modelo de amenazas), §15.3 (controles confirmados), §12, §18 y §19 (leídos).
- `docs/reviews/CTO-ARCHITECTURE.md` §5 (STRIDE), §6 (formato propuesto) y §1/§8 (condiciones C1–C5) (leídos).

**Convenciones:** `[OBSERVADO]` = cita literal o hecho leído en los documentos anteriores. `[SUPUESTO]` = juicio técnico del revisor no confirmado por el diseño. `[NO VERIFICADO]` = afirmación que no puede sostenerse con evidencia en este acta.

---

## 1. Veredicto y decisión operativa

### 1.1 Veredicto

**APROBADO CON CONDICIONES.**

El formato propuesto es **estructuralmente correcto y direccionalmente aceptable**: el modo de operación única es un AEAD estándar bien delimitado, y el modo streaming incorpora los tres elementos que la spec y el CTO exigen (nonce único por chunk, AAD que cubre índice/longitud/cabecera, y registro de cierre que vincula el total). No se ha identificado una falla criptográfica demostrada que invalide el esquema.

Sin embargo, el propio diseño declara **abiertas y no resueltas** cuatro decisiones criptográficas sustantivas (construcción de nonce, suficiencia de 96 bits, separación de clave para el commit, cotas de DoS) y **no se ha ejecutado ninguna prueba**. Conforme a la regla de gobernanza aplicable («si hay duda criptográfica, bloquear streaming»), la existencia de esas dudas documentadas impide la aprobación plena.

### 1.2 Decisión operativa

**streaming NO PUEDE implementarse todavía.**

**Motivo:** la construcción XOR de nonce y la separación de usos de clave del commit están expresamente marcadas como `[REVISIÓN CRIPTOGRÁFICA PENDIENTE]` en el diseño (§3.2 y §3.4), y el propio documento afirma en §4.3: `[OBSERVADO]` *«Ninguna de las construcciones descritas en las secciones 2 a 4 ha sido revisada ni aprobada»*. No existe además evidencia de ejecución de la batería de pruebas adversarial (CA-07 y prueba 9 permanecen bloqueados, `[OBSERVADO]` §4.3 y SPEC §19). En consecuencia `core/streaming.py` debe permanecer como espacio reservado sin funcionalidad (diseño §6.1), y no puede invocarse desde CLI, servicio ni prueba.

El modo de **operación única** no es objeto del bloqueo criptográfico de este acta, pero sigue supeditado a la condición C1 (verificación real de la biblioteca) y a la puerta F1-05 de aprobación del CO; este acta no autoriza su implementación.

---

## 2. Análisis STRIDE aplicado al formato

| # | Amenaza | STRIDE | Control evaluado | Dictamen |
|---|---|---|---|---|
| 1 | Manipulación de cabecera / cuerpo | Tampering | `[OBSERVADO]` §2.2 y §3.3: cabecera completa como AAD, byte a byte; versión y suite validados además explícitamente antes de la primitiva. | Mitigado en diseño. Condicionado a que el AAD se construya desde los bytes leídos (F-10). |
| 2 | Clave incorrecta | Spoofing / Tampering (fallo de autenticación) | `[OBSERVADO]` §5.1: error genérico «clave incorrecta o archivo manipulado», sin distinción de causa; §5.7 sin filtrado. | Mitigado en diseño; requiere prueba de no divergencia de mensaje/código (F-03). |
| 3 | Truncado (último chunk, commit, a mitad de chunk) | Tampering | `[OBSERVADO]` §3.1/§3.4/§3.7: `plaintext_len` y `chunk_count` autenticados, commit que enlaza `tag_N-1`, verificación de bytes finales. | Mitigado **en diseño**, **no verificado en ejecución** (F-03). |
| 4 | Reordenamiento | Tampering | `[OBSERVADO]` §3.3: `i` en `AAD_i` y en el nonce derivado; parseo exige `i == indice_esperado`. | Mitigado en diseño; no verificado (F-03). |
| 5 | Duplicación e inserción de chunk | Tampering | `[OBSERVADO]` §3.3/§3.4: `chunk_count` y `plaintext_len` en cada `AAD_i` y en el commit; `H_stream` contiene `base_nonce` por archivo, lo que impide injertar chunks de otro archivo con la misma clave. | Mitigado en diseño; no verificado (F-03). |
| 6 | Reutilización de nonce | Tampering / Information Disclosure | `[OBSERVADO]` §3.2: biyección XOR intra-archivo, contador reservado, prohibición de derivar del `key_id`, no reanudación con el mismo `base_nonce`. | **No aprobado**: construcción propia no publicada y presupuesto por clave no acotado (F-01, F-04). |
| 7 | Archivos grandes / DoS | DoS | `[OBSERVADO]` §3.5: `MAX_CHUNK_SIZE`, `MAX_FILE_SIZE`, `MAX_CHUNK_COUNT`, memoria O(`chunk_size`). | **No aprobado**: cotas no verificadas, sin control de espacio en disco ni validación explícita en descifrado (F-05, F-06). |
| 8 | Salida incompleta | Tampering / DoS | `[OBSERVADO]` §3.7 y §5: verificación de todas las etiquetas y del commit antes de promover; temporal en el mismo directorio y renombrado atómico; limpieza en error. | Mitigado en diseño dependiente de la capa `files/`; permisos Windows y limpieza sin verificar (C-05, C-06). |
| 9 | Exposición de claves / nonce / etiquetas | Information Disclosure | `[OBSERVADO]` §5.7 y CTO §5 amenaza 9: sin claves, nonce crudo ni etiquetas en logs; permisos 0600/ACL; clave nunca dentro del archivo (§1.1). | Mitigado en diseño. `[SUPUESTO]` el mecanismo ACL de Windows permanece sin verificar en Fase 2 (condición C1/C4). |

Trazabilidad: SPEC §15.1 amenazas reconocidas y controles; CTO §5 amenazas 1, 3, 5, 6, 9, 10 y «reutilización de nonce».

---

## 3. Revisión criptográfica específica

### (a) Unicidad de nonce intra e inter archivos

`[OBSERVADO]` §3.2: `T_i = 0x00000000 || uint64_be(i)`, `nonce_i = base_nonce XOR T_i`, con `base_nonce` de 12 bytes del RNG del SO.

**Intra-archivo — correcta.** Los 4 bytes altos de `T_i` son siempre cero, por lo que `nonce_i = (base[0:4], base[4:12] XOR i)`. Para `i ≠ j` con `i,j ∈ [0, N-1]`, `uint64_be(i) ≠ uint64_be(j)` y la XOR es una biyección sobre los 8 bytes bajos, por lo que `nonce_i ≠ nonce_j`. No hay vuelta al cero porque `N` está acotado. `[SUPUESTO]` el análisis es algebraico, no ejecutado.

**Inter-archivo — suficiente en el modelo estándar, con reserva.** Cada nonce es marginalmente uniforme en 96 bits (32 altos aleatorios por archivo + 64 bajos desplazados por `i`). La probabilidad de colisión entre `q` chunks cifrados con la misma clave es del orden de `q²/2^97` (cotа birthday de 96 bits), no `2^-96` por par simple. Con `q = 2^32` resulta ≈ `2^-33`: aceptable. Coincide con `[OBSERVADO]` §3.2.2 en que **no es garantía matemática absoluta**, sino probabilística. Se acepta con la condición F-04 (presupuesto de invocaciones por clave).

**Conclusión:** la construcción es *funcionalmente equivalente* al patrón estándar «prefijo aleatorio || contador» de NIST SP 800-38D §8.2.1, pero formulada como XOR, lo que la presenta como diseño propio. `[SUPUESTO]` debe reformularse como construcción publicada o acompañarse de argumento formal (F-01).

### (b) Separación del contador reservado para commit

`[OBSERVADO]` §3.2: `T_commit = 0x00000000 || uint64_be(2^64-1)`; `[OBSERVADO]` §3.5: `MAX_CHUNK_COUNT = 2^32-1`.

**Correcta.** Los índices de datos satisfacen `i ≤ N-1 ≤ 2^32-2 < 2^64-1`, por lo que el contador `2^64-1` nunca coincide con un chunk de datos. además `nonce_commit = (base[0:4], base[4:12] XOR 0xFF…FF) = (base[0:4], ~base[4:12])`, valor alcanzable por un nonce de datos solo si `i = 2^64-1`, excluido. No hay solapamiento. El extremo superior del contador no se usa para datos, así que no hay desbordamiento. **Sin hallazgo.**

### (c) Derivación de clave para el commit

`[OBSERVADO]` §3.4: `commit_tag = AES-256-GCM(key, nonce_commit, "", AAD = M_commit)`; `[OBSERVADO]` §3.4: *«Seguridad debe decidir si exige una clave de commit derivada mediante HKDF (primitiva estándar) para una separación estricta de usos de la clave»*.

**Respuesta técnica:** desde el modelo de seguridad de GCM, **un nonce distinto es suficiente**: el requisito de GCM es unicidad de `(clave, nonce)`, y (b) demuestra que `nonce_commit` nunca se repite. **No hay ataque demostrado** derivado de usar la misma clave con ese nonce reservado; la inclusión de `tag_N-1` como AAD de una segunda operación GCM no introduce dependencia algebraica explotables porque `tag_N-1` se calcula antes y el mensaje es distinto.

**Pero** ello no constituye *separación de dominio de uso de clave*. En un esquema con un registro de compromiso, la práctica recomendada es derivar `K_commit` con HKDF-Expand y una etiqueta de dominio explícita, por tres razones: (i) defensa en profundidad ante un error futuro de reutilización de nonce; (ii) separación auditable entre «cifrar datos» y «autenticar integridad de la secuencia»; (iii) el registro no debe interpretarse como *key commitment* (ver F-08). La decisión está abierta en el diseño y, por la regla de duda criptográfica, **bloquea streaming** hasta resolverse (F-02).

`[SUPUESTO]` La derivación, si se adopta, debe hacerse desde la clave maestra con dominio separado —p. ej. `HKDF-Expand(PRK, "BLACKVAULT/COMMIT/v1" || key_id || H_stream, 32)`— y **nunca desde `key_id`**, que es público y su derivación está prohibida por SPEC §15.3/CTO §5.

### (d) AAD canónico y campos incluidos

`[OBSERVADO]` §2.2: `AAD_single` = cabecera completa byte a byte. `[OBSERVADO]` §3.3: `AAD_i = "BVCHNK01" || H_stream || uint64_be(i) || uint32_be(clen_i)`.

Cubiertos: magic, versión, suite, flags, `key_id`, `nonce_len`, `base_nonce`, `plaintext_len`, `chunk_size`, `chunk_count`, metadatos, índice y longitud de chunk. **Completo y suficiente.** Los prefijos de dominio `"BVCHNK01"` y `"BVCMIT01"` son distintos entre sí y del magic `"BLACKVLT"`, lo que evita confusión entre modos. `[OBSERVADO]` §2.2 exige construir el AAD desde bytes leídos y no re-serializar; esa misma exigencia debe hacerse explícita para `H_stream` (F-10). `[OBSERVADO]` §2.1/§3.1 fijan `metadata_len = 0` en v1 y rechazo de valores distintos de cero; correcto. Revisar `flags` con máscara estricta (F-09).

### (e) Detección de truncado, reordenamiento y duplicación

`[OBSERVADO]` §3.3, §3.4 y §3.7 pasos 2–4. El esquema detecta:

- **Truncado** de chunks finales: `chunk_count` en cabecera autenticada + commit ausente ⇒ rechazo.
- **Truncado** a mitad de chunk: `clen_i` en `AAD_i` y `plaintext_len` en cabecera ⇒ fallo de longitud/tag.
- **Reordenamiento**: `i` en `AAD_i` y en el nonce; además `i == indice_esperado`.
- **Duplicación/inserción**: desplaza índices y contradice `chunk_count`/`plaintext_len`; un chunk de otro archivo falla porque `H_stream` incluye `base_nonce` distinto.
- **Bytes añadidos tras el commit**: verificación explícita de ausencia de bytes finales (§3.7 paso 4).

**Conclusión:** la cobertura analítica es correcta. **No hay evidencia de ejecución** de estos casos; por tanto la detección queda calificada como *diseñada, no verificada* (F-03). Debe incluirse además el caso de eliminar el commit y presentar el último chunk como cierre, y el de reutilizar un commit de otro archivo.

### (f) Límites de tamaño y resistencia a DoS

`[OBSERVADO]` §3.5: `chunk_size` 1 MiB por defecto, `MAX_CHUNK_SIZE` 64 MiB, `MAX_FILE_SIZE` 2^40 (1 TiB), `MAX_CHUNK_COUNT` 2^32-1, memoria O(`chunk_size`); `[OBSERVADO]` §3.5: *«Límites propuestos, no verificados ni aprobados»*.

- La memoria está acotada y el número de etiquetas con 1 TiB / 1 MiB es ≈ 2^20: manejable.
- `chunk_size > 0` no se valida explícitamente en la lista de descifrado (§3.7 paso 1): `ceil(plaintext_len / 0)` es indefinido ⇒ riesgo de división por cero / bucle infinito (F-06).
- `MAX_FILE_SIZE = 1 TiB` no es una cota útil de DoS en equipos con discos menores: agotar el espacio del temporal es un DoS real sin verificación de espacio libre (F-05).
- En descifrado, `plaintext_len` y `chunk_count` son bytes no autenticados hasta verificar etiquetas; deben cotejarse con las cotas **antes** de any bucle o asignación (F-06).
- El rechazo por exceso sin temporal huérfano es una exigencia del diseño (§3.5) no verificada.

### (g) Política de archivo vacío

`[OBSERVADO]` §2.4: entrada de 0 bytes permitida, cuerpo vacío, etiqueta GCM de 16 bytes; `[OBSERVADO]` §2.4: *«Confirmar que la verificación de la etiqueta se ejecuta efectivamente cuando el cuerpo está vacío (no debe existir un atajo que omita open() por longitud cero)»*. `[OBSERVADO]` §3.6: en streaming, `N = 1`, `clen_0 = 0`, `tag_0` y `commit_tag` obligatorios.

Coherente con SPEC §19 prueba 8. La política es aceptable **condicionada** a la prueba de que un tag manipulado en un archivo vacío provoca rechazo y a que unos bytes añadidos tras un `plaintext_len = 0` también se rechazan: el atajo de «longitud cero ⇒ devolver vacío sin verificar» es un fallo clásico (F-07).

---

## 4. Hallazgos

| ID | Severidad | Tipo | Hallazgo y evidencia | Remediación concreta |
|---|---|---|---|---|
| **F-01** | **ALTO** | OBSERVADO | §3.2.5: *«La construcción XOR propuesta debe ser confirmada o sustituida por una construcción estándar publicada. Este documento no afirma que sea la opción óptima»*. Esquema propio de derivación de nonce sin análisis formal. | Adoptar el patrón publicado NIST SP 800-38D §8.2.1 (prefijo aleatorio || contador, con la mitad baja usada como contador) o un AEAD con nonce de 192 bits, **o** acompañar la XOR de un argumento formal firmado por Seguridad y CTO. Hasta entonces, bloqueo. |
| **F-02** | **ALTO** | OBSERVADO | §3.4: separación de clave para commit sin decidir: *«Seguridad debe decidir si exige una clave de commit derivada mediante HKDF»*. Nonce distinto basta para GCM pero no da dominio separado. | Derivar `K_commit = HKDF-Expand(PRK, etiqueta de dominio "BLACKVAULT/COMMIT/v1" || contexto, 32)` y usarla solo para `commit_tag`. Si se conserva clave única, documentar argumento formal de no superposición de nonces y obtener firma conjunta CTO + Seguridad. Nunca derivar de `key_id`. |
| **F-03** | **ALTO** | OBSERVADO / NO VERIFICADO | §4.3: *«REVISIÓN CRIPTOGRÁFICA PENDIENTE… CA-07 y la prueba 9 permanecen bloqueados»*. No se han ejecutado pruebas de manipulación, truncado, reordenamiento, duplicación, clave incorrecta ni vacío. | Ejecutar antes de cualquier implementación la batería adversarial (C-04) con evidencia registrada; sin ella no se afirma detección alguna. Responsables: QA + Seguridad. |
| **F-04** | **MEDIO** | OBSERVADO + SUPUESTO | §3.5 acota `chunk_count` **por archivo** (`2^32-1`), pero no el total de invocaciones GCM **por clave**. Con IV aleatorio, SP 800-38D recomienda ≤ 2^32 invocaciones por clave; una clave reutilizada en muchos archivos puede superarlo. | Definir y documentar un presupuesto de chunks por clave (contador persistente o rotación de clave), o demostrar que el modelo de uso lo mantiene muy por debajo de 2^32. Registrar en `DECISIONS.md`. |
| **F-05** | **MEDIO** | OBSERVADO + SUPUESTO | §3.5 fija `MAX_FILE_SIZE = 1 TiB` sin comprobación de espacio libre; §3.5 exige que el rechazo no deje temporal huérfano, sin verificar. | Comprobar espacio libre disponible antes de crear el temporal, con margen; hacer `MAX_FILE_SIZE` configurable con valor por defecto conservador; verificar limpieza del temporal en el caso de espacio insuficiente. |
| **F-06** | **MEDIO** | OBSERVADO | §3.7 paso 1 valida `chunk_size <= MAX_CHUNK_SIZE` pero no `chunk_size >= 1`, ni explícitamente `plaintext_len <= MAX_FILE_SIZE` y `chunk_count <= MAX_CHUNK_COUNT` en descifrado; §3.1 define `N = max(1, ceil(plaintext_len / chunk_size))`. | Añadir validación explícita y temprana de `1 <= chunk_size <= MAX_CHUNK_SIZE`, `plaintext_len <= MAX_FILE_SIZE`, `N == ceil(plaintext_len/chunk_size)`, `chunk_count == N`, `header_len == 69 + metadata_len`, antes de cualquier bucle o asignación de memoria. |
| **F-07** | **MEDIO** | OBSERVADO | §2.4 y §3.6: verificación de etiqueta con cuerpo vacío marcada como `[REVISIÓN CRIPTOGRÁFICA PENDIENTE]`; riesgo de atajo que omita `open()` por longitud cero. | Prueba obligatoria: manipular el tag de un archivo vacío (debe rechazar) y añadir un byte tras un `plaintext_len = 0` (debe rechazar). Implementar sin ramas de retorno anticipado para longitud cero. |
| **F-08** | **BAJO** | SUPUESTO | El término «registro de compromiso» (§3.4) puede interpretarse como *key commitment*. AES-GCM no es un AEAD comprometido: el commit del diseño liga la secuencia de chunks, **no** la clave. | Aclarar la semántica del registro en el diseño: «prueba de completitud de la secuencia», no compromiso criptográfico de clave. Si se requiriera key-commitment, adoptar un AEAD comprometido o esquema con clave de commit separada (F-02). |
| **F-09** | **BAJO** | OBSERVADO | §2.1/§3.1: *«bits 1-7 reservados a 0»* sin exigir rechazo explícito si están a 1. | Validar `flags` con comparación estricta (`0x00` en modo único, `0x01` en streaming); cualquier otro valor ⇒ rechazo de formato no soportado, sin degradación (CA-14). |
| **F-10** | **BAJO** | OBSERVADO | §2.2 exige construir el AAD desde bytes leídos; §3.3 no repite la exigencia para `H_stream` en streaming. | Extender literalmente la regla de §2.2 a `AAD_i` y a `M_commit`: `H_stream` debe ser la copia byte-a-byte de la cabecera leída, jamás una re-serialización de campos interpretados. |
| **F-11** | **BAJO** | OBSERVADO + SUPUESTO | §1.1 decide el modo por `plaintext_len` frente a `UMBRAL_STREAMING` (valor no fijado, `[SUPUESTO]`), mientras §2.1/§3.1 codifican el modo en `flags`. Riesgo de ambigüedad si el umbralConfig cambia entre cifrado y descifrado. | Establecer que en descifrado el modo se decide **exclusivamente** por `flags` autenticado y la coherencia con `header_len`; el umbral es solo decisión de enrutamiento en cifrado y nunca se reevalúa al leer. |
| **F-12** | **MEDIO** | OBSERVADO | CTO §1/C1 y SPEC §11: ninguna biblioteca AES-256-GCM está verificada (venv + versión fijada + prueba mínima + registro). Todo el análisis de este acta asume la primitiva. | Cerrar la condición C1 antes de escribir cualquier código: verificar `cryptography`/`AESGCM` con versión fijada, prueba de ida y vuelta y de fallo de autenticación, registrando versión, comando, salida y SO. |

**Resumen:** 12 hallazgos — 3 ALTO (F-01, F-02, F-03), 5 MEDIO (F-04, F-05, F-06, F-07, F-12), 4 BAJO (F-08, F-09, F-10, F-11).

---

## 5. Condiciones para aprobar streaming y verificadores

| # | Condición | Quién la verifica |
|---|---|---|
| **C-01** | Resuelta la construcción de nonce: construcción publicada o argumento formal firmado; cerrados F-01 y F-04. | Cybersecurity Engineer + CTO/Software Architect |
| **C-02** | Resuelta la separación de usos de clave del commit (HKDF con dominio separado o clave única con argumento formal firmado); cerrado F-02. | Cybersecurity Engineer + CTO |
| **C-03** | Cotas de DoS validadas con datos reales: espacio libre, temporales huérfanos, `chunk_size >= 1`, cotas verificadas en descifrado (F-05, F-06). | CTO + Senior Backend Engineer + QA |
| **C-04** | Batería adversarial ejecutada con evidencia: truncado en varias posiciones (incluido último chunk y commit), intercambio de dos chunks, duplicación, inserción de chunk de otro archivo, bytes tras el commit, eliminación del commit, clave incorrecta, archivo vacío con tag manipulado, `chunk_size = 0`, exceso de cotas. | QA + Cybersecurity Engineer |
| **C-05** | Condición C1 cerrada: biblioteca AES-GCM verificada en venv con versión fijada y prueba mínima registrada (F-12). | Senior Backend Engineer + CTO |
| **C-06** | Revisión de código del parseo canónico, AAD desde bytes leídos, máscara de `flags`, ausencia de re-salida antes de verificar y mensajes de error uniformes (F-09, F-10, F-11). | Code Reviewer + Cybersecurity Engineer |
| **C-07** | Decisiones registradas en `DECISIONS.md`, limitación documentada en `BLOCKERS.md`/README y aprobación explícita del CO (puerta F1-05 y condición C5). | PM + CO |
| **C-08** | Confirmación documentada de que el error es indistinguible entre clave incorrecta, manipulación, índice y commit (SPEC §15.1, RNF-13). | Cybersecurity Engineer + QA |

Mientras cualquiera de C-01 a C-08 permanezca abierta, rige lo previsto en el diseño §6.1: `core/streaming.py` sin funcionalidad, sin invocación desde CLI/servicio/prueba, y CA-07 y prueba 9 siguen bloqueados. El diseño debe revisarse y volverse a someter; no se aprueba por silencio ni por transcurso de tiempo.

---

## 6. Declaración de no ejecución y no aprobación de implementación

**Se declara expresamente que, en la elaboración de este acta, no se han ejecutado pruebas criptográficas, de integridad, de rendimiento ni de penetración; no se ha creado entorno virtual, instalado dependencia, cifrado ni descifrado ningún archivo, ni verificado biblioteca alguna.** El análisis es exclusivamente documental y algebraico sobre los textos citados.

**Este acta no aprueba implementación alguna.** No autoriza escribir ni modificar `core/streaming.py` ni cualquier módulo relacionado; no declara tecnología verificada; no da por superados CA-07, CA-09 ni la prueba 9; y no sustituye la aprobación explícita del CO (F1-05, condición C5) ni la verificación de la condición C1. El veredicto «APROBADO CON CONDICIONES» se refiere únicamente a la aceptación del **diseño como base de trabajo**, con streaming bloqueado hasta que las condiciones de la sección 5 se cumplan y se verifiquen.

---

## 7. Cierre

El formato de operación única es aceptable como diseño. El formato streaming es **direccionalmente sólido pero no aprobado para implementación**: sus tres decisiones criptográficas abiertas (nonce, commit, cotas) y la ausencia total de evidencia de pruebas exigen mantener el bloqueo. Veredicto: **APROBADO CON CONDICIONES**; decisión operativa: **streaming NO PUEDE implementarse todavía**.
