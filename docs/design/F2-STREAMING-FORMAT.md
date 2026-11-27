# BLACKVAULT — Formato autenticado para archivos grandes (Fase 2, diseño)

> **PROPUESTA SUJETA A REVISIÓN DE SEGURIDAD.** Este documento es un diseño presentado para revisión del CTO/Software Architect y del Cybersecurity Engineer. **No autoriza implementación**, no declara tecnología verificada, no aprueba el formato por bloques y no sustituye la aprobación explícita del CO (puerta F1-05). Ningún componente aquí descrito debe escribirse en código antes de que la revisión criptográfica quede documentada y aprobada (condición C2, decisión 5).

## 0. Estado, alcance y fuentes

| Concepto | Valor |
|---|---|
| Fase | Fase 2 — Diseño (no implementación). |
| Condición atendida | C2 — Formato autenticado para archivos grandes. |
| Decisión atendida | Decisión 5 — resuelta como «diseñar en Fase 2 y someter a revisión del CTO y Seguridad ANTES de implementar streaming». |
| Estado del diseño | PROPUESTA SUJETA A REVISIÓN DE SEGURIDAD / REVISIÓN CRIPTOGRÁFICA PENDIENTE. |
| Acción prohibida | Escribir o modificar código de `core/streaming.py` o de cualquier módulo relacionado. |

Fuentes consultadas para este diseño, sin modificarlas:

- `docs/spec/BLACKVAULT-SPEC.md`: §8 RF-23, §12 (modelo de datos preliminar), §15.1 (modelo de amenazas), §19 (prueba 8 — archivos vacíos; prueba 9 — archivos grandes), decisión 5 y anexo (H-01, C2).
- `docs/reviews/CTO-ARCHITECTURE.md`: §6 (formato de archivo cifrado propuesto), §2 (capas), §3 (estructura de directorios), §5 (STRIDE).

Convenciones de etiquetado heredadas de la spec:

- `[REQUISITO CONFIRMADO]` — procede de la spec o de la revisión del CTO; no es negociable en este diseño.
- `[PROPUESTA SUJETA A REVISIÓN DE SEGURIDAD]` — juicio técnico de diseño que requiere dictamen explícito del Cybersecurity Engineer antes de adoptarse.
- `[REVISIÓN CRIPTOGRÁFICA PENDIENTE]` — punto concreto que permanece sin validar; no se da por correcto.
- `[SUPUESTO]` — juicio técnico no confirmado; debe registrarse en `DECISIONS.md` si se adopta.

---

## 1. Principios generales

1. `[REQUISITO CONFIRMADO]` La clave nunca viaja dentro del archivo cifrado; solo su identificador (RF-06, SPEC §12).
2. `[REQUISITO CONFIRMADO]` Toda la cabecera se autentica como datos adicionales autenticados (AAD); cualquier cambio en versión, nonce o identificador de clave provoca fallo de autenticación (SPEC §12, CTO §6).
3. `[REQUISITO CONFIRMADO]` La salida definitiva solo se promueve después de verificar todas las etiquetas y el registro de cierre (SPEC §12, CA-07).
4. `[REQUISITO CONFIRMADO]` No se implementan algoritmos propios; se emplea AES-256-GCM con etiqueta de 16 bytes y generador seguro del sistema operativo (RNF-01, RF-01, RF-02, §15.3).
5. `[REQUISITO CONFIRMADO]` Versión de formato desconocida se rechaza de forma explícita, sin degradación automática (RF-19, CA-14).
6. `[PROPUESTA SUJETA A REVISIÓN DE SEGURIDAD]` El formato es autocontenido y de longitud determinista a partir de la cabecera, de modo que las operaciones 06 y 07 puedan informar sin descifrar contenido (RF-13, RF-20).

### 1.1 Determinación del modo de operación

`[PROPUESTA SUJETA A REVISIÓN DE SEGURIDAD]` El modo se decide por el tamaño del plaintext, medido antes de cifrar:

- `plaintext_len <= UMBRAL_STREAMING` → **modo de operación única** (sección 2).
- `plaintext_len > UMBRAL_STREAMING` → **modo streaming autenticado** (sección 3).

`[SUPUESTO]` El valor concreto de `UMBRAL_STREAMING` no se fija aquí: depende de mediciones de rendimiento reales (RNF-12) y es decisión de Nivel 2 del PM con revisión del CTO, a registrar en `DECISIONS.md`. El valor propuesto a medir es del orden de varios MiB; **no se afirma como umbral verificado**. El archivo vacío (0 bytes) se enruta al modo de operación única por defecto.

---

## 2. Formato para archivos pequeños (modo de operación única)

Una sola operación AES-256-GCM sobre todo el plaintext. `[REQUISITO CONFIRMADO]` RF-01, RF-02 y RF-11.

### 2.1 Cabecera — campos, longitudes y orden canónico

Todos los enteros se serializan en **big-endian**. El orden siguiente es el orden canónico de serialización y el orden de aparición en disco. No se permite reordenar campos ni omitir los de longitud fija.

| # | Campo | Longitud | Valor en v1 | Finalidad |
|---|---|---|---|---|
| 1 | `magic` | 8 bytes ASCII | `BLACKVLT` | Identificación del formato antes de parsear (RF-19). |
| 2 | `version` | 2 bytes (uint16) | `0x0001` | Versión de formato (RF-19, CA-13). |
| 3 | `suite` | 1 byte | `0x01` | Suite criptográfica: `0x01` = AES-256-GCM, etiqueta 16 bytes. |
| 4 | `flags` | 1 byte | `0x00` | bit 0 = 0 (modo operación única); bits 1-7 reservados a 0. |
| 5 | `key_id` | 16 bytes aleatorios | RNG del SO | Asociación clave-archivo (RF-06, RF-14). |
| 6 | `nonce_len` | 1 byte | `12` (0x0C) | Longitud del nonce en bytes; debe validarse igual a 12. |
| 7 | `nonce` | 12 bytes aleatorios | RNG del SO | Nonce de la operación única (RF-02). |
| 8 | `header_len` | 4 bytes (uint32) | `57 + metadata_len` | Longitud total de la cabecera serializada, incluido este campo. |
| 9 | `plaintext_len` | 8 bytes (uint64) | longitud del plaintext | Comprobación temprana de longitud y detección de truncado. |
| 10 | `metadata_len` | 4 bytes (uint32) | `0` en v1 | Longitud del bloque de metadatos. |
| 11 | `metadata` | `metadata_len` bytes | vacío en v1 | Metadatos serializados de forma determinista; reservados en v1. |

Longitud fija de la cabecera en v1: 8+2+1+1+16+1+12+4+8+4 = **57 bytes** (`metadata_len = 0`).

`[PROPUESTA SUJETA A REVISIÓN DE SEGURIDAD]` Si en una versión futura se define contenido para `metadata`, su serialización debe ser canónica (longitud prefijada, sin mapas con orden indeterminado, sin marcas de tiempo locales ambiguas) y todo su contenido queda cubierto por el AAD. Un `metadata_len` distinto de cero en v1 se rechaza como formato no soportado, sin intentar interpretarlo.

### 2.2 Serialización canónica y AAD

`[PROPUESTA SUJETA A REVISIÓN DE SEGURIDAD]` El AAD es **la cabecera completa, byte a byte**, en el orden de la tabla anterior:

```
AAD_single = magic || version || suite || flags || key_id ||
             nonce_len || nonce || header_len || plaintext_len ||
             metadata_len || metadata
```

Consecuencias exigibles:

- El AAD debe construirse a partir de los bytes leídos, no regenerarse a partir de valores interpretados: si un campo se normaliza antes de construir el AAD, un atacante podría explotar la diferencia. Se requiere comparar la representación canónica esperada con la serialización observada antes de usar cualquier campo para control de flujo.
- `header_len` queda autenticado: un cambio en la longitud declarada provoca fallo de etiqueta.
- `version` y `suite` quedan autenticados, pero **además** se validan explícitamente antes de invocar la primitiva; un valor desconocido se rechaza sin degradación (CA-14). La autenticación y la validación son controles complementarios, no sustitutos.

### 2.3 Cuerpo y etiqueta

```
archivo = cabecera (H) || ciphertext || tag_GCM (16 bytes)
```

- `ciphertext` = AES-256-GCM(key, nonce, plaintext, AAD_single); longitud igual a `plaintext_len`.
- `tag_GCM` = 16 bytes, calculados sobre `ciphertext` y `AAD_single`.
- En descifrado: validar cabecera → comprobar que la longitud del cuerpo coincide con `plaintext_len` → verificar `tag_GCM` → solo entonces escribir en el archivo temporal.

### 2.4 Archivo vacío

`[REQUISITO CONFIRMADO — comportamiento propuesto en SPEC §19 prueba 8, pendiente de validación del CTO y Seguridad]` Se permite cifrar una entrada de 0 bytes. La operación produce `plaintext_len = 0`, `ciphertext` vacío y una etiqueta GCM de **16 bytes**. El descifrado devuelve un archivo vacío y el SHA-256 del recuperado coincide con el de la entrada vacía. `[REVISIÓN CRIPTOGRÁFICA PENDIENTE]` Confirmar que la verificación de la etiqueta se ejecuta efectivamente cuando el cuerpo está vacío (no debe existir un atajo que omita `open()` por longitud cero).

---

## 3. Formato streaming autenticado para archivos grandes

`[PROPUESTA SUJETA A REVISIÓN DE SEGURIDAD]` Diseño completo desarrollado a partir de CTO §6 y SPEC §12. Toda la sección está sujeta a revisión criptográfica; ningún campo se da por definitivo.

### 3.1 Cabecera streaming

| # | Campo | Longitud | Valor en v1 | Finalidad |
|---|---|---|---|---|
| 1 | `magic` | 8 bytes ASCII | `BLACKVLT` | Identificación del formato. |
| 2 | `version` | 2 bytes (uint16) | `0x0001` | Versión de formato. |
| 3 | `suite` | 1 byte | `0x01` | AES-256-GCM, etiqueta 16 bytes. |
| 4 | `flags` | 1 byte | `0x01` | bit 0 = 1 (modo streaming); bits 1-7 a 0. |
| 5 | `key_id` | 16 bytes aleatorios | RNG del SO | Asociación clave-archivo. |
| 6 | `nonce_len` | 1 byte | `12` | Longitud del nonce base y de los nonce derivados. |
| 7 | `base_nonce` | 12 bytes aleatorios | RNG del SO | Base para la derivación de nonce por chunk. |
| 8 | `header_len` | 4 bytes (uint32) | `69 + metadata_len` | Longitud total de la cabecera. |
| 9 | `plaintext_len` | 8 bytes (uint64) | longitud total del plaintext | Vincula todos los chunks y el commit al total. |
| 10 | `chunk_size` | 4 bytes (uint32) | tamaño máximo de chunk | Define `N = max(1, ceil(plaintext_len / chunk_size))`. |
| 11 | `chunk_count` | 8 bytes (uint64) | `N` | Número total de chunks, fijado antes de cifrar. |
| 12 | `metadata_len` | 4 bytes (uint32) | `0` en v1 | Longitud de metadatos. |
| 13 | `metadata` | `metadata_len` bytes | vacío en v1 | Metadatos canónicos, autenticados. |

Longitud fija en v1: 8+2+1+1+16+1+12+4+8+4+8+4 = **69 bytes**.

`[PROPUESTA SUJETA A REVISIÓN DE SEGURIDAD]` `N` se calcula a partir de `plaintext_len` y `chunk_size` antes de iniciar el cifrado, se escribe en la cabecera y se incluye en el AAD de **cada** chunk. No se admite un conteo estimado ni un valor «desconocido».

### 3.2 Derivación de nonce y garantía de no reutilización

`[PROPUESTA SUJETA A REVISIÓN DE SEGURIDAD]` Sea `base_nonce` un valor de 12 bytes obtenido del generador seguro del SO **exclusivamente para esta operación de cifrado**. Para el chunk de índice `i` (`0 <= i < N`):

```
T_i      = 0x00 0x00 0x00 0x00 || uint64_be(i)      (12 bytes)
nonce_i  = base_nonce XOR T_i                        (XOR byte a byte)
```

Para el registro de compromiso se reserva el contador `i = 2^64 - 1`:

```
T_commit = 0x00 0x00 0x00 0x00 || uint64_be(2^64 - 1)
nonce_commit = base_nonce XOR T_commit
```

Garantías que se alegan y deben verificarse:

1. **Unicidad intra-archivo.** La XOR con una constante es una biyección; por tanto `i != j` implica `nonce_i != nonce_j`. Los contadores son monótonamente crecientes y `N` está acotado (sección 3.5), por lo que no hay desbordamiento ni vuelta al cero.
2. **Unicidad inter-archivo.** `base_nonce` es aleatorio de 96 bits por operación. La probabilidad de colisión entre dos archivos es despreciable, pero **no es una garantía matemática absoluta**; `[REVISIÓN CRIPTOGRÁFICA PENDIENTE]` confirmar si se considera suficiente o si se exige una construcción con garantía estructural (por ejemplo, prefijo aleatorio de 64 bits más contador de 32 bits con registro de uso).
3. **Sin reanudación con el mismo nonce base.** `[PROPUESTA SUJETA A REVISIÓN DE SEGURIDAD]` Una operación interrumpida se reinicia desde cero con un `base_nonce` nuevo. No se reanuda un cifrado parcial reutilizando la cabecera ya escrita: hacerlo podría repetir parejas clave-nonce si el contador se reinicia.
4. **El nonce no se deriva del `key_id`.** `[REQUISITO CONFIRMADO]` SPEC §15.1 y CTO §5: prohibido derivar el nonce del identificador de clave.
5. `[REVISIÓN CRIPTOGRÁFICA PENDIENTE]` La construcción XOR propuesta debe ser confirmada o sustituida por una construcción estándar publicada. Este documento **no afirma** que sea la opción óptima; la decide Seguridad.

### 3.3 Registro por chunk y AAD

Cada chunk se registra en disco con longitud prefijada:

```
chunk_i = uint64_be(i) || uint32_be(clen_i) || ciphertext_i || tag_i (16 bytes)
```

- `clen_i` = longitud de `ciphertext_i` en bytes; en GCM coincide con la longitud del fragmento de plaintext.
- `ciphertext_i` = AES-256-GCM(key, `nonce_i`, `plaintext_i`, `AAD_i`).
- `tag_i` = 16 bytes.

AAD canónico del chunk:

```
AAD_i = "BVCHNK01" (8 bytes ASCII) || H_stream || uint64_be(i) || uint32_be(clen_i)
```

donde `H_stream` es la cabecera completa serializada (los 69 bytes fijos más `metadata`), byte a byte. En consecuencia quedan autenticados, para cada chunk: magic, versión, suite, flags, `key_id`, `base_nonce`, `plaintext_len`, `chunk_size`, `chunk_count`, metadatos, índice de chunk y longitud del fragmento.

`[PROPUESTA SUJETA A REVISIÓN DE SEGURIDAD]` Reglas de análisis antes de leer el cuerpo de un chunk, para impedir que un valor no autenticado dirija la lectura:

- rechazar `i >= chunk_count` y rechazar `i != indice_esperado` (el esperado es el contador de chunks ya procesados);
- rechazar `clen_i > chunk_size` y rechazar que `clen_i` desborde los bytes restantes del archivo;
- no asignar memoria ni escribir salida basándose únicamente en `clen_i` sin estas comprobaciones;
- todos los chunks excepto el último deben tener `clen_i == chunk_size` (en caso contrario se rechaza, salvo que se trate del último fragmento).

### 3.4 Registro final de compromiso (commit)

`[PROPUESTA SUJETA A REVISIÓN DE SEGURIDAD]` Al final del archivo se añade un registro de cierre:

```
commit = "BVCMIT01" (8 bytes ASCII) || uint64_be(chunk_count) || tag_N-1 (16 bytes) || commit_tag (16 bytes)
```

Longitud total del registro: 48 bytes. Mensaje autenticado del commit:

```
M_commit = "BVCMIT01" || H_stream || uint64_be(chunk_count) || tag_N-1
commit_tag = AES-256-GCM(key, nonce_commit, "" , AAD = M_commit)   (salida: 16 bytes)
```

Propósito: vincular criptográficamente el número total de chunks y la etiqueta del último chunk con la cabecera. Aun cuando cada chunk esté autenticado, el commit es la prueba de que la secuencia está **completa** y de que no se ha eliminado el registro de cierre. Se verifica siempre, incluido el caso `N = 1`.

`[REVISIÓN CRIPTOGRÁFICA PENDIENTE]` Dos decisiones quedan expresamente abiertas:

- **Separación de clave.** La propuesta usa la misma clave AES con `nonce_commit` distinto. Seguridad debe decidir si exige una clave de commit derivada mediante HKDF (primitiva estándar) para una separación estricta de usos de la clave. No se adopta ninguna de las dos sin dictamen.
- **Reutilización de `tag_N-1`.** Debe confirmarse que incluir una etiqueta GCM como entrada de un segundo AAD no introduce una dependencia indeseada entre usos de la misma clave.

### 3.5 Límites máximos

`[PROPUESTA SUJETA A REVISIÓN DE SEGURIDAD]` Límites propuestos, **no verificados ni aprobados**:

| Parámetro | Valor propuesto | Justificación / condición |
|---|---|---|
| `chunk_size` | 1 MiB (1 048 576 bytes) por defecto | Equilibrio entre memoria residente y número de etiquetas; a medir con datos reales (RNF-12). Debe ser `> 0` y `<= MAX_CHUNK_SIZE`. |
| `MAX_CHUNK_SIZE` | 64 MiB (67 108 864 bytes) | Cota superior admitida en la cabecera; un valor mayor se rechaza. |
| `MAX_FILE_SIZE` | 2^40 bytes (1 TiB) | Cota de DoS por tamaño y de espacio en temporal. Un archivo mayor se rechaza con mensaje claro; no se trunca ni se procesa parcialmente. |
| `MAX_CHUNK_COUNT` | 2^32 - 1 | Muy por debajo del contador reservado `2^64 - 1`; evita vuelta del contador. Con 1 MiB, `MAX_FILE_SIZE` implica solo 2^20 chunks. |
| Memoria residente | O(`chunk_size`) | Nunca se carga el archivo completo en memoria; el contenido verificado se escribe a un archivo temporal. |

`[REVISIÓN CRIPTOGRÁFICA PENDIENTE]` Seguridad debe validar que estas cotas son suficientes contra DoS (incluido espacio en disco del temporal y número de etiquetas a verificar) y que el rechazo por exceso no deja salida ni temporal huérfano.

### 3.6 Política para archivo vacío

`[REQUISITO CONFIRMADO — SPEC §19 prueba 8; REVISIÓN CRIPTOGRÁFICA PENDIENTE]` Coherente con la sección 2.4: entrada de 0 bytes permitida; una sola etiqueta GCM de 16 bytes sin cuerpo de datos; descifrado vacío con SHA-256 coincidente. Si por configuración un archivo vacío se enrutara al modo streaming, se define `N = 1`, `clen_0 = 0`, un `tag_0` de 16 bytes y el registro de commit; la verificación de `tag_0` y de `commit_tag` es obligatoria en ambos casos. La política por defecto es enrutarlo al modo de operación única.

### 3.7 Secuencia de cifrado y de verificación

Cifrado:

1. Medir `plaintext_len`; rechazar si excede `MAX_FILE_SIZE`.
2. Obtener `base_nonce` del RNG del SO; calcular `N` y serializar la cabecera.
3. Escribir la cabecera en el archivo temporal.
4. Para `i = 0 .. N-1`: derivar `nonce_i`, construir `AAD_i`, cifrar el fragmento, escribir `chunk_i`.
5. Calcular el commit con `nonce_commit` y `tag_N-1`; escribir el registro de commit.
6. Verificar internamente la secuencia escrita (recomendación: re-leer y validar antes de promover) y aplicar la regla de la sección 5.

Descifrado / verificación:

1. Leer y validar la cabecera (magic, versión soportada, suite, flags, `nonce_len == 12`, `chunk_size <= MAX_CHUNK_SIZE`, `N` coherente con `plaintext_len` y `chunk_size`, longitudes).
2. Para `i = 0 .. N-1`: comprobar índice y `clen_i` según 3.3, derivar `nonce_i`, construir `AAD_i`, **verificar `tag_i` antes de usar el plaintext**; escribir el fragmento verificado al temporal.
3. Leer el registro de commit; verificar `chunk_count`, reconstruir `M_commit` y verificar `commit_tag`.
4. Comprobar que no quedan bytes después del commit (detección de datos añadidos).
5. Solo entonces promover el temporal a la ruta definitiva (operación 02) o descartar la salida (operación 06).

---

## 4. Análisis de riesgos criptográficos

### 4.1 Por qué no basta con AES-GCM por bloques independientes sin commit ni AAD

`[REVISIÓN CRIPTOGRÁFICA PENDIENTE]` Riesgos que motivan la prohibición de «improvisar AES-GCM por bloques» (BRIEF §10, RF-23, CTO §6):

1. **Reutilización de nonce (nonce reuse).** Si cada bloque se cifra con el mismo nonce y la misma clave, se reutiliza el flujo de clave. En GCM esto destruye la confidencialidad del XOR de los plaintexts y puede permitir recuperar el autenticador HF (GHASH) y forjar etiquetas. Un nonce aleatorio «por archivo» reutilizado en todos sus bloques es equivalente a este caso. Un contador sin acotar que vuelve a cero tras interrupción también reintroduce la reutilización.
2. **Truncado (truncate).** Con bloques independientes sin registro de cierre, retirar los últimos bloques (o el último fragmento a mitad) produce una secuencia donde todos los bloques presentes siguen siendo válidos. El descifrador no tiene forma de saber que faltó contenido: entrega una salida parcial que parece auténtica.
3. **Reordenamiento (reorder).** Si el índice de bloque no forma parte del AAD, intercambiar dos bloques de igual longitud conserva etiquetas válidas. El resultado descifrado es distinto del original pero criptográficamente «correcto»: pérdida de integridad sin ninguna alerta.
4. **Duplicación e inserción.** Sin un conteo total autenticado, repetir un bloque o insertar uno de otro archivo de la misma clave no se detecta.
5. **Manipulación de cabecera.** Si versión, nonce base, `key_id` o longitudes no se autentican, un atacante puede modificar el encaminamiento del parseo (por ejemplo, `chunk_size`) antes de que se verifique cualquier etiqueta, provocando reinterpretación del cuerpo o degradación silenciosa de versión.
6. **Salida parcial.** Sin verificación global previa a la promoción del archivo temporal, un fallo en el último bloque deja un archivo de salida incompleto que aparenta validez (RNF-05, RNF-06, CA-05).

### 4.2 Cómo el diseño propuesto lo mitiga

| Riesgo | Mitigación propuesta | Sección |
|---|---|---|
| Nonce reuse | Nonce derivado por XOR de `base_nonce` aleatorio de 96 bits con un contador `i` estrictamente creciente; bijection garantiza unicidad intra-archivo; `N` acotado; contador reservado para commit; sin reanudación con el mismo `base_nonce`; prohibido derivar del `key_id`. | 3.2 |
| Truncado | `plaintext_len` y `chunk_count` en cabecera autenticada; commit que vincula `chunk_count` y `tag_N-1`; verificación de bytes finales; rechazo si falta el commit. | 3.1, 3.4, 3.7 |
| Reordenamiento | `i` incluido en `AAD_i` y en el nonce derivado; el parseo exige `i == indice_esperado`. | 3.2, 3.3 |
| Duplicación / inserción | `chunk_count` y `plaintext_len` autenticados en cada `AAD_i` y en el commit. | 3.3, 3.4 |
| Manipulación de cabecera | Cabecera completa como AAD en modo único y en streaming; validación explícita de versión/suite/longitudes sin degradación. | 2.2, 3.3, 3.7 |
| Salida parcial | Verificación de todas las etiquetas y del commit antes de promover el temporal; borrado del temporal en cualquier fallo. | 5 |

`[PROPUESTA SUJETA A REVISIÓN DE SEGURIDAD]` El diseño no elimina por sí solo la necesidad de revisión: desplaza el riesgo a tres puntos que Seguridad debe validar (construcción de nonce, separación de usos de clave en el commit y cotas de DoS). Ninguno se declara resuelto.

### 4.3 Estado de la revisión

> **REVISIÓN CRIPTOGRÁFICA PENDIENTE.** Ninguna de las construcciones descritas en las secciones 2 a 4 ha sido revisada ni aprobada. En particular continúan abiertos: la construcción XOR de nonce, la elección entre clave única con nonce reservado frente a clave de commit derivada por HKDF, la suficiencia de la aleatoriedad de 96 bits del `base_nonce`, los límites de tamaño y la política de archivo vacío. CA-07 y la prueba 9 permanecen bloqueados (SPEC §18 y §19).

---

## 5. Reglas de fallo y escritura segura

`[REQUISITO CONFIRMADO]` RNF-05, RNF-06, RF-11, RF-12, CA-05; CTO §5 (amenazas 1, 3, 6 y 10). `[PROPUESTA SUJETA A REVISIÓN DE SEGURIDAD]` la instrumentación concreta.

1. **Fallo en cualquier chunk.** Si `tag_i` no verifica para cualquier `i`, se aborta de inmediato: no se escribe más contenido, no se promueve el temporal y no se entrega salida. El mensaje al operador es genérico —«clave incorrecta o archivo manipulado»— sin indicar si falló la clave, la integridad, el índice o el commit (SPEC §15.1, RNF-13).
2. **Fallo del commit.** Truncado, registro de commit ausente, `chunk_count` inconsistente o `commit_tag` inválido producen el mismo error genérico y la misma ausencia de salida.
3. **Archivo temporal.** Toda salida se escribe primero en un archivo temporal ubicado en el **mismo directorio** que el destino, con nombre único (sufijo aleatorio) y permisos restrictivos desde la creación (0600 en Unix; ACL de solo propietario en Windows, mecanismo a verificar en Fase 2). El archivo original nunca se modifica ni se elimina (RF-09).
4. **Renombrado atómico.** Solo tras verificar todas las etiquetas y el commit se renombra el temporal a la ruta definitiva. Si el destino existe, se requiere autorización explícita previa (RF-10); el renombrado es la última etapa.
5. **Limpieza.** En cualquier error, interrupción o renombrado fallido se elimina el temporal. Se documenta una limpieza best-effort de temporales huérfanos al iniciar una operación, sin borrar archivos que no correspondan al prefijo propio.
6. **Operación de verificación (06).** Utiliza exactamente el mismo analizador y verificador que el descifrado, pero DESCARTA el contenido: nunca entrega plaintext ni crea la salida definitiva.
7. **Sin filtrado de detalles.** Ningún mensaje, log ni reporte incluye clave, contraseña, nonce crudo, etiquetas ni la causa criptográfica exacta del fallo (RNF-02, RNF-13).

---

## 6. Condiciones de aprobación

`[PROPUESTA SUJETA A REVISIÓN DE SEGURIDAD]` Para que el diseño pase a implementación, el **Cybersecurity Engineer** debe emitir un dictamen documentado (revisor, fecha, alcance, observaciones citadas y veredicto explícito, conforme a CA-09) que verifique al menos:

1. **STRIDE.** Revisión del modelo de amenazas aplicado al formato, con atención a Tampering (manipulación de cabecera, reordenamiento, duplicación, truncado), DoS (tamaño, número de chunks, espacio en temporal) e Information Disclosure (nonce, etiquetas y claves en logs o salida).
2. **Nonce.** Corrección de la derivación por contador, unicidad intra e inter-archivo, monotonicidad, cotas contra desbordamiento, política de no reanudación con el mismo `base_nonce` y prohibición de derivarlo del `key_id`. Debe pronunciarse sobre la construcción XOR frente a una construcción estándar publicada.
3. **AAD.** Que la serialización canónica es inequívoca, que cubre magic, versión, suite, flags, `key_id`, `base_nonce`, `plaintext_len`, `chunk_size`, `chunk_count`, metadatos, índice y longitud de chunk, y que ningún campo no autenticado gobierna el parseo antes de la verificación.
4. **Commit.** Que el registro de cierre cubre el número de chunks y la última etiqueta, usa un nonce o clave de uso distinto, se verifica incluso con `N = 1`, y detecta eliminación del propio registro. Debe resolver la cuestión de separación de clave (HKDF) indicada en 3.4.
5. **Truncado y reordenamiento.** Casos de prueba que recorten el archivo en varias posiciones (incluido el último chunk y el commit), intercambien dos chunks, dupliquen un chunk y añadan bytes tras el commit; todos deben rechazarse sin salida.
6. **DoS por tamaño.** Suficiencia de `MAX_CHUNK_SIZE`, `MAX_FILE_SIZE` y `MAX_CHUNK_COUNT`; límite de memoria O(`chunk_size`); comportamiento de rechazo por encima de las cotas sin temporales huérfanos.
7. **Archivo vacío y versión.** Confirmación de la política de 0 bytes con etiqueta de 16 bytes y verificación efectiva; rechazo explícito de versión no soportada sin degradación (CA-14).
8. **Escritura y errores.** Temp en el mismo directorio, permisos restrictivos, renombrado atómico posterior a la verificación, limpieza y mensajes genéricos.

### 6.1 Consecuencia de no aprobación

`[PROPUESTA SUJETA A REVISIÓN DE SEGURIDAD]` Si el dictamen es desfavorable o queda incompleto:

- **No se implementa streaming.** `core/streaming.py` permanece como espacio reservado sin funcionalidad; ningún servicio, comando de CLI ni prueba 9 puede invocarlo.
- **Se documenta la limitación.** La limitación se registra en `DECISIONS.md`, en `BLOCKERS.md` y en el README (CA-10, apartado 9: limitaciones conocidas y decisiones abiertas), indicando que los archivos por encima del umbral no se procesan con este formato.
- **CA-07 y prueba 9 siguen bloqueados** y no se afirma resultado alguno sobre ellos (SPEC §18, §19).
- Comportamiento temporal propuesto para archivos grandes mientras no haya aprobación: rechazo explícito con mensaje claro, o procesamiento en modo de operación única solo si la memoria disponible lo permite y así se documenta. **No se permite** un modo por bloques «temporal» ni un esquema improvisado como sustituto.
- El diseño se revisa y se vuelve a someter; no se da por aprobado por silencio ni por transcurso de tiempo.

---

## 7. Impacto en la estructura de directorios y contratos

`[PROPUESTA SUJETA A REVISIÓN DE SEGURIDAD]` No se crea ni modifica ningún archivo de código en esta fase. El único cambio estructural previsto, **tras aprobación**, sería la activación del espacio reservado ya previsto en CTO §3:

```
src/blackvault/core/
├── crypto.py      # contrato de primitivas (ver nota de correspondencia)
├── nonce.py       # generación aleatoria del nonce base (CTO §3)
├── aead.py        # único contacto con la biblioteca AES-GCM (CTO §3)
├── kdf.py         # Argon2id opcional; NO habilitado en v1 (decisión 3)
└── streaming.py   # ESPACIO RESERVADO — sin funcionalidad hasta aprobación
```

**Nota de correspondencia.** Este documento nombra `core/crypto.py` como la fachada contractual de criptografía exigida por el encargo. En `CTO-ARCHITECTURE.md` §3 esa responsabilidad aparece repartida entre `core/aead.py` y `core/nonce.py`. `[SUPUESTO]` La denominación definitiva (`crypto.py` como fachada única o `aead.py` + `nonce.py` separados) es decisión de Nivel 2 del CTO y debe registrarse en `DECISIONS.md`; **ninguna de las dos se da por aprobada**. Los contratos siguientes se expresan contra la interfaz lógica, independientemente del nombre de archivo final.

### 7.1 Contrato con `core/crypto.py` (fachada criptográfica)

- `sell(nonce, plaintext, aad) -> (ciphertext, tag)` con etiqueta de 16 bytes; único punto de contacto con la biblioteca AES-256-GCM verificada en Fase 2 (condición C1).
- `open(nonce, ciphertext, tag, aad) -> plaintext | error_autenticacion`, sin distinguir causas en el error expuesto.
- `random_bytes(n)` para `key_id` y `base_nonce`, usando exclusivamente el RNG del SO (RF-02, RF-03).
- Operación de commit: `sell(nonce_commit, "", M_commit) -> commit_tag`, o, si Seguridad exige separación de clave, provisión de clave derivada por HKDF desde la fachada. **Pendiente de decisión.**
- `core/` permanece puro: no conoce rutas, formatos de archivo ni terminal; no importa `cli/`, `keys/`, `files/` ni `integrity/` (CTO §2).

### 7.2 Contrato con `files/`

- `files/paths.py`: validación y canonicalización de rutas (RF-07); `core/streaming.py` no decide rutas.
- `files/io_stream.py`: entrega bloques de longitud `chunk_size` al llamador y recibe bloques ya verificados para escritura; implementa la lectura/escritura por flujo (RF-23). `core/streaming.py` no realiza E/S directa: opera sobre bloques o sobre manejadores que recibe por inyección.
- `files/safe_write.py`: creación del temporal en el mismo directorio, permisos restrictivos, renombrado atómico y limpieza (RNF-05, RNF-06). `core/streaming.py` solo indica «promover» o «descartar».
- Regla de dependencia: `files/` no implementa criptografía (CTO §2).

### 7.3 Contrato con `integrity/`

- `integrity/format.py`: posee la serialización canónica y el parseo de la cabecera, la construcción del AAD (2.2 y 3.3) y la validación de versión, suite y longitudes (RF-19, CA-13, CA-14). `core/streaming.py` **no reimplementa** el parseo.
- `integrity/verifier.py`: ejecuta la verificación independiente de etiquetas, del commit y de ausencia de bytes posteriores (RF-13); devuelve solo resultado de verificación, nunca contenido a la CLI.
- `core/streaming.py` coordina el flujo por chunks invocando a `core/crypto.py` y a `integrity/`; la decisión de promover la salida corresponde a `services/` a través de `files/safe_write.py`.

### 7.4 Regla de gobernanza de capas

`[REQUISITO CONFIRMADO]` La CLI nunca importa criptografía ni `core/` (CTO §2, SPEC §10.1); la verificación estática de esta regla se registra como evidencia (SPEC §19). `services/` es el único orquestador. Ninguna de las conexiones anteriores se activa mientras `core/streaming.py` siga siendo un espacio reservado.

---

## 8. Cierre

Este documento es una propuesta de diseño en revisión. No autoriza implementación, no declara ninguna biblioteca verificada, no aprueba el formato por bloques, no afirma que CA-07 o la prueba 9 estén superados y no sustituye la aprobación explícita del CO (F1-05) ni el dictamen del Cybersecurity Engineer. Toda decisión aquí propuesta debe registrarse en `DECISIONS.md` solo cuando sea aprobada.
