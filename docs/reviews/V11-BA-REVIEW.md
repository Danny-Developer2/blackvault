# BLACKVAULT — Revisión del Business Analyst (FASE 1, incremento v1.1)

- **Documento:** `docs/reviews/V11-BA-REVIEW.md`.
- **Revisor:** Business Analyst — Departamento de Ingeniería (Hermes).
- **Fecha:** 2026-11-27.
- **Régimen:** SOLO LECTURA. No se ha programado, instalado ni modificado código, spec, actas ni gobernanza. Único archivo escrito: el presente acta.
- **Documento revisado:** `docs/spec/BLACKVAULT-V1.1-SPEC.md` (503 líneas, leído íntegramente).
- **Contraste:** `docs/spec/BLACKVAULT-SPEC.md` (v1.0), `docs/spec/BRIEF.md`, `docs/reviews/SEC-FORMAT-REVIEW.md` y `DECISIONS.md` §32 (punto 9).
- **Alcance del revisor:** cobertura del requisito nuevo del CO, verificabilidad de los criterios de aceptación y coherencia con v1.0 y con la gobernanza. La viabilidad criptográfica y la arquitectura se remiten al CTO y a Seguridad.
- **Convenciones:** **[OBSERVADO]** = cita literal o hecho leído en un documento. **[SUPUESTO]** = interpretación del revisor, no confirmada por el CO. **[NO VERIFICADO]** = afirmación que no puede sostenerse con evidencia en este acta.

---

## 1. Veredicto

**REQUIERE AJUSTES.**

La spec v1.1 **sí cubre el requisito nuevo del CO** en su dimensión funcional: cifrar `<HOME>/Downloads/Photos/Photos-1-001` (directorio plano, 708 archivos, 1.3 GB) mediante streaming autenticado, con rechazo explícito de las alternativas que el CO descartó (dividir en partes y cifrar archivo por archivo). La trazabilidad es sólida, el régimen de etiquetado es explícito y la spec respeta el bloqueo de Seguridad, la puerta F1-05 y la prohibición de programar o declarar tecnología verificada. No hay contradicción abierta con la spec v1.0 ni con la gobernanza (§6).

No se aprueba en su forma actual por tres razones:

1. El formato de salida de carpetas (contenedor único `.bvault` frente a árbol espejo) **sigue siendo una decisión pendiente del CO** (decisión v1.1-1, §434-438), pero los criterios de aceptación y las pruebas están redactados **como si el contenedor único ya estuviera elegido**. El criterio rector del incremento no es estable (BA-V11-01).
2. Cuatro decisiones de producto siguen abiertas (metadatos, enlaces simbólicos, semántica de instantánea y cotas) y afectan a CA-V11-01/02/08/09 sin que la declaración condicionada de §18 las mencione (BA-V11-02).
3. Varios criterios declarados «MEDIBLE» carecen de umbral, métrica o disparador determinista: O(`chunk_size`) sin métrica, carrera de archivos modificados sin inyección controlada, «mensaje claro» sin clasificación de errores, y compatibilidad de versiones sin definir (BA-V11-03 a BA-V11-06).

Los ajustes son locales: no exigen reescribir la spec ni reabrir el alcance aprobado, y no impiden la revisión del CTO ni la consolidación del PM. Ningún hallazgo autoriza a iniciar implementación.

---

## 2. Matriz de cobertura del requisito nuevo (CO, `DECISIONS.md` §32 → spec v1.1)

| # | Componente del requisito del CO | Sección(es) de la v1.1 | Estado | Observación |
|---|---|---|---|---|
| 1 | Cifrar el directorio concreto de 708 archivos / 1.3 GB | «Estado real verificado» (l. 31-37), §2 (l. 83-84), §3 (l. 93), CA-V11-02 (l. 310), P-27/P-28 (l. 352-353) | CUMPLE | Evidencia de solo lectura citada (`ls -ld`, `find | wc -l`, `du -sh`, `stat`). Directorio plano, 0 enlaces simbólicos, mayor archivo ≈10,2 MiB. |
| 2 | Streaming **autenticado** (no solo por bloques) | §7.1 (l. 135-139), RF-24/25/31/32 (l. 167-175), §10.3 (l. 209-213), §12 (l. 232-235), CA-V11-03/07/08/10, P-14 a P-26 | CUMPLE (diseño) | Cubierto como propuesta de cierre de F-01..F-12. **[NO VERIFICADO]** en ejecución; bloqueo vigente. |
| 3 | Rechazo explícito de «por partes» y «archivo por archivo» | §2 (l. 83), §3 (l. 97), §7.2 (l. 143-150), `DECISIONS.md` §32 | CUMPLE | El CO lo eligió; la spec documenta la consecuencia (nombres y estructura en claro en B2) y no lo presenta como alternativa equivalente. |
| 4 | Conservar nombres, rutas relativas, subdirectorios y directorios vacíos | §5 (l. 106), §7.2 (l. 151-153), RF-27/28/29/30, CA-V11-02/09, P-27 a P-33 | CUMPLE* | *Condicionado a la decisión v1.1-1: las pruebas y el CA están redactados para B1 (BA-V11-01). |
| 5 | Salida atómica, sin árbol a medias ni temporales huérfanos | §6.1 (l. 119), RF-29 (l. 172), RNF-16 (l. 186), CA-V11-04 (l. 312), P-33/P-34 | CUMPLE | Criterio medible «antes y después» de la inspección del directorio de trabajo. |
| 6 | Detección de cambios concurrentes en los archivos de origen | §7.2 (l. 152), RF-28 (l. 171), CA-V11-09 (l. 317), P-30 (l. 355) | PARCIAL | Cubierto en diseño; el CA no es reproducible de forma determinista (BA-V11-05). |
| 7 | «1.3 GB exige streaming» como dependencia funcional | l. 36, §2 (l. 84), §3 (l. 93), §7.2 B1 (l. 147), CA-V11-01/P-14 | CUMPLE* | *Válido solo si se produce un contenedor único; con B2 el archivo mayor es ≈10,2 MiB y la afirmación decae (BA-V11-01). |
| 8 | Bloqueo de Seguridad y gobernanza (sin código, sin bibliotecas verificadas, F1-05) | «Regla de bloqueo» (l. 39-41), §11 (l. 219-225), §15.2 (l. 264-269), §17 (l. 301-302), §20 (l. 388-397), §22 (l. 421-430), Anexos A/B | CUMPLE | Coherente con `SEC-FORMAT-REVIEW.md` §1.2, §4 y §5. Sin hallazgos. |
| 9 | Criterios y plan de pruebas con evidencia | §18 (l. 305-319), §19.1-19.5 (l. 321-382), CA-V11-06 | PARCIAL | 13 pruebas originales + 22 nuevas (P-14..P-35) con matriz CA↔prueba. Criterios no todos verificables (§4 y BA-V11-02..06). |

**Resumen:** 7 CUMPLE · 2 PARCIAL · 0 AUSENTE sobre 9 componentes. La cobertura funcional del requisito del CO es completa; los parciales son de verificabilidad y de estabilidad de la decisión de formato.

---

## 3. Hallazgos numerados

Severidad: ALTO = afecta a la estabilidad del criterio rector o a la verificabilidad de varios CA; MEDIO = afecta a un CA o a la trazabilidad; BAJO = mejora de precisión o evidencia.

### BA-V11-01 — ALTO — Contenedor único `.bvault` frente a árbol espejo: decisión abierta, criterios y pruebas escritos como si B1 estuviera aprobada

- **[OBSERVADO]** §7.2 (l. 143-150): «Dos opciones planteadas al CO», B1 recomendada y «B2 queda como decisión pendiente del CO (decisión v1.1-1)».
- **[OBSERVADO]** Decisiones pendientes, #1 (l. 438): «Formato de salida para carpetas: contenedor único frente a árbol espejo [...] Afecta directamente al CA-V11-02 y a la necesidad de streaming.»
- **[OBSERVADO]** RF-26 (l. 169) sí declara «sujeto a la decisión v1.1-1», pero **CA-V11-01 y CA-V11-02** (l. 309-310), §6.1 (l. 118), §10.3 (l. 211-212), §12 (l. 232-235) y las pruebas P-14, P-27 a P-33 (l. 334, 352-358) usan `.bvault`, `chunk_count`, manifiesto único y `H_stream` como si B1 fuera irreversible.
- **[OBSERVADO]** `DECISIONS.md` §32 confirma «streaming autenticado y soporte para carpetas», pero **no** especifica el formato de salida; la elección de B1 es recomendación del Spec Writer, no decisión del CO.
- **Impacto:** si el CO eligiera B2, caen CA-V11-01 (no existe archivo de 1.3 GB), CA-V11-02 (no existe `.bvault`), la promoción atómica de un único temporal, la cobertura de `H_stream` para injertos entre archivos y la justificación de streaming. La spec no puede presentar esos CA como medibles hasta cerrar la decisión.
- **[SUPUESTO]** El plan de pruebas P-14..P-35 se ejecutará tal cual y el equipo tratará B1 como aprobada por silencio. Debe evitarse por escrito.

### BA-V11-02 — MEDIO — La declaración condicionada de §18 no incluye cuatro decisiones de producto pendientes que afectan a los CA

- **[OBSERVADO]** §18 (l. 307) condiciona los CA nuevos solo a «cierre de F-01..F-12 y C-01..C-08, verificación de bibliotecas (C1) y aprobación del CO».
- **[OBSERVADO]** Siguen abiertas las decisiones v1.1-3 (metadatos, l. 440), v1.1-5 (enlaces simbólicos y tipos no regulares, l. 442), v1.1-6 (semántica de instantánea, l. 443) y v1.1-8 (cotas `MAX_FILE_SIZE`/`MAX_ENTRIES`, l. 445).
- **Impacto:** CA-V11-02 no dice si «árbol y nombres intactos» incluye permisos/fechas; CA-V11-08 no puede verificarse sin valor de cota; CA-V11-09 depende de la política de instantánea; RF-30/P-31 dependen de la política de enlaces. El cierre de Seguridad no resuelve ninguna de esas decisiones.
- **[SUPUESTO]** El Spec Writer consideró esas decisiones «operativas de Nivel 2» y por eso no las condicionó. Aun así, afectan al resultado observable y deben figurar en §18 o en la matriz §19.5.

### BA-V11-03 — MEDIO — Compatibilidad de formatos entre v1.0 (`0x0001`) y v1.1 (`0x0002`) sin definir

- **[OBSERVADO]** §6.1 (l. 116 y 121): «Todas las funcionalidades de v1.0 [...] permanecen» y «v1.0 usa `version = 0x0001`; el formato v1.1 propone `version = 0x0002`. Rechazo de versiones no soportadas sin degradación (CA-14 de v1.0)».
- **[OBSERVADO]** §7.3 (l. 157): `[01]/[02] conservan su comportamiento v1.0 para archivos pequeños`; §10.3 (l. 211) y §12 (l. 232) introducen `kind`, `entry_count` y nueva cabecera.
- **[OBSERVADO]** CA-V11-08 (l. 316) exige rechazo de «versión no soportada» sin enumerar qué versiones son soportadas en v1.1. CA-14 de v1.0 (spec v1.0 l. 326) exige rechazo explícito sin degradación.
- **Impacto:** no se puede verificar si un `.enc` v1.0 debe seguir abriéndose en v1.1. Si `0x0001` pasa a ser «no soportada», se contradice «todas las funcionalidades de v1.0 permanecen»; si debe abrirse, falta un CA y una prueba que lo demuestre.
- **[SUPUESTO]** La intención es mantener la compatibilidad de lectura con `0x0001`. Debe confirmarse y traducirse en criterio y prueba.

### BA-V11-04 — MEDIO — Criterios «MEDIBLE» sin umbral, métrica o método de detección (CA-V11-07 y CA-V11-05)

- **[OBSERVADO]** CA-V11-07 (l. 315): «el búfer de contenido se mantiene O(`chunk_size`) y **no se observa crecimiento proporcional** al archivo; se registra el método de medición y el valor observado».
- **[OBSERVADO]** RNF-14 (l. 184) exige además que el manifiesto se procese con límite de entradas residentes o por streaming; CA-V11-07 solo cubre el cuerpo de 1.3 GB, no las 708 entradas.
- **[OBSERVADO]** CA-V11-05 (l. 313): «No aparecen claves, contraseñas, nonces ni etiquetas en logs, reportes ni configuración; se inspeccionan todos los artefactos generados», sin definir cómo se reconoce un nonce binario/Base64 dentro de un log.
- **Impacto:** `O(...)` es una afirmación asintótica, no una medición; «no se observa» y «el método se registra» hacen el criterio autocertificado. La detección de nonces requiere sembrar valores conocidos y buscarlos.
- **[SUPUESTO]** La intención es acotar la memoria pico del proceso. Recomendación: fijar pico RSS ≤ k·`chunk_size` + sobrecarga constante, con herramienta y comando citados, más un CA para el manifiesto de 708 entradas.

### BA-V11-05 — MEDIO — CA-V11-09 (cambio concurrente de fuentes) no tiene disparador determinista

- **[OBSERVADO]** CA-V11-09 (l. 317): «Si un archivo de origen desaparece, se renombra o se modifica durante la operación, la operación aborta y no promueve salida.»
- **[OBSERVADO]** §7.2 (l. 152) define la instantánea con `mtime_ns`, `(device, inode)`, `re-stat` antes de leer y hash en el manifiesto; P-30 (l. 355) repite el caso sin indicar cómo se fuerza la condición.
- **Impacto:** en una operación de 1.3 GB la ventana temporal existe, pero sin un punto de inyección (pausa, hook de prueba o fixture controlada) el caso no es reproducible ni su evidencia es comparable entre ejecuciones. Un `re-stat` que ocurra antes o después del cambio hace que el resultado dependa del azar.
- **[SUPUESTO]** QA podrá sincronizar manualmente el cambio con la lectura. Debe sustituirse por un mecanismo definido en §19.3.

### BA-V11-06 — MEDIO — «Mensaje claro» de CA-V11-08 frente a mensaje genérico e indistinguible de RF-36/RNF-17/§14

- **[OBSERVADO]** CA-V11-08 (l. 316): «Se rechazan **con mensaje claro**: versión no soportada, `flags` con bits reservados, `chunk_size = 0`, `chunk_count` incoherente y tamaño por encima de las cotas».
- **[OBSERVADO]** RF-36 (l. 179) y RNF-17 (l. 187) exigen mensaje indistinguible entre clave incorrecta, manipulación, índice y commit, sin causa criptográfica; §14 (l. 253) repite «mensaje de error genérico y uniforme»; §7.2 (l. 152) usa para cambios concurrentes «un mensaje operativo indistinguible de origen de fallo».
- **Impacto:** no está clasificado qué errores pueden tener mensaje específico (formato/cota) y cuáles deben ser uniformes (autenticidad). Sin esa tabla, CA-V11-08 y RF-36 pueden verificarse en sentidos opuestos.
- **[SUPUESTO]** La distinción pretendida es «formato inválido → mensaje operativo; fallo de autenticidad → mensaje genérico». Debe escribirse explícitamente y reflejarse en P-23/P-24 y CA-V11-03.

### BA-V11-07 — BAJO — CA-V11-01 depende de un `MAX_FILE_SIZE` por defecto que aún no existe

- **[OBSERVADO]** CA-V11-01 (l. 309): «Un archivo de 1.3 GB se cifra y se descifra [...]».
- **[OBSERVADO]** RNF-15 (l. 185): «`MAX_FILE_SIZE` debe ser configurable con valor por defecto conservador»; decisión v1.1-8 (l. 445) deja el valor pendiente; §6.1 (l. 121) mantiene el umbral operativo de 64 MiB solo como enrutamiento.
- **Impacto:** si el valor conservador por defecto queda por debajo de 1.3 GB, el CA falla por cota antes que por cifrado. Falta declarar que el valor de prueba debe ser ≥1.3 GB + margen o que el CA usa una configuración de prueba explícita.

### BA-V11-08 — BAJO — CA-V11-02 no exige capturar la línea base del origen antes de cifrar

- **[OBSERVADO]** CA-V11-02 (l. 310) compara «la lista de rutas relativas del destino [...] con la de origen y el SHA-256 de cada archivo».
- **[OBSERVADO]** §19.4 (l. 362-366) exige comando, entrada, salida, código, hash, SO y versión, pero no menciona el volcado previo de rutas y hashes del directorio de origen.
- **Impacto:** sin línea base fechada y registrada, la comparación no es reproducible por un auditor después de la operación. Es un ajuste de evidencia, no de diseño.

### BA-V11-09 — BAJO — RNF-19 («sesión razonable») no es verificable y no aparece en la matriz CA↔pruebas

- **[OBSERVADO]** RNF-19 (l. 189): «[SUPUESTO] El rendimiento con 1.3 GB debe permitir completar la operación en una sesión razonable; el umbral y el tamaño de chunk definitivos requieren medición real (RNF-12) y no se afirman.»
- **[OBSERVADO]** La matriz §19.5 (l. 368-382) no asocia ningún CA a RNF-19; CA-V11-06 (l. 314) exige registrar duración solo dentro de CA-V11-01.
- **Impacto:** al ser SUPUESTO no es exigible, pero conviene retirarlo de requisitos o convertirlo en objetivo de medición sin umbral, para que no se interprete como criterio de aceptación encubierto.

### BA-V11-10 — BAJO — La exclusión v1.0 de directorios y `DECISIONS.md` §38 no se declara explícitamente sustituida

- **[OBSERVADO]** spec v1.0 §6.2 (l. 103) y `DECISIONS.md` §38 registran «cifrado de directorios completos [...] fuera de alcance» como SUPUESTO pendiente de confirmación.
- **[OBSERVADO]** `DECISIONS.md` §32 confirma el cambio de alcance v1.1; la v1.1 §3 (l. 92-93) describe la exclusión v1.0 y el caso del CO, pero no dice en una frase que §6.2/§38 quedan supernumerados por §32.
- **Impacto:** riesgo de trazabilidad: un auditor podría leer simultáneamente «directorios excluidos (pendiente)» y «directorios incluidos (confirmado)». Añadir una línea de sustitución en el encabezado de la v1.1 y en `DECISIONS.md` (por el PM, no por este revisor).

---

## 4. Ambigüedad dedicada: contenedor único `.bvault` frente a árbol espejo

| Aspecto | B1 — contenedor único (recomendada en §7.2) | B2 — árbol espejo de `.enc` + manifiesto |
|---|---|---|
| Estado en la spec | `[PROPUESTA SUJETA A VALIDACIÓN]`; decisión v1.1-1 **abierta** | Alternativa presentada, **no descartada por el CO** |
| Salida | Un `.bvault` con manifiesto autenticado | N `.enc` + manifiesto autenticado separado |
| Streaming | Obligado por el contenedor de 1.3 GB (l. 36) | No obligado: el mayor archivo es ≈10,2 MiB (l. 35-36) |
| Atomicidad | Renombrado atómico de un temporal | No atómica; árboles parciales posibles (l. 148) |
| Confidencialidad de nombres | Nombres y rutas cifrados en el manifiesto | Estructura y nombres en claro (l. 148) |
| CA y pruebas que lo asumen | CA-V11-01/02/04, P-14, P-27..P-33, §10.3, §12 | Ningún CA o prueba dedicada; solo se describe como descartada |
| Lo que debe decidir el CO | Formato de salida, **antes** de congelar CA-V11 y P-14..P-35 | Igual |

**Conclusión del BA:** la recomendación técnica de B1 está bien argumentada (§7.2, cinco razones) y es coherente con el objetivo del CO de proteger el directorio como unidad. El defecto no es la recomendación, sino que la spec **no marca los CA y las pruebas como dependientes de esa decisión**, y que §18 solo condiciona su ejecución a Seguridad/C1/CO, no a v1.1-1. Mientras la decisión esté abierta, CA-V11-01 y CA-V11-02 deben leerse como «verificables en su diseño de prueba para B1», no como criterios del producto.

---

## 5. Criterios no verificables o verificables solo de forma condicionada

| Criterio / requisito | Situación | Hallazgo |
|---|---|---|
| CA-V11-01 (1.3 GB ida y vuelta) | Diseño verificable; bloqueado por Seguridad/C1/CO **y** por B1 y por `MAX_FILE_SIZE` sin fijar | BA-V11-01, BA-V11-07 |
| CA-V11-02 (708 archivos, árbol y nombres) | Diseño verificable; depende de B1, de la política de metadatos (v1.1-3) y de línea base no exigida | BA-V11-01, BA-V11-02, BA-V11-08 |
| CA-V11-03 (8 rechazos adversariales) | Diseño verificable; bloqueado por F-03/C-04; el caso de inserción exige dos archivos con la misma clave, sin fixture definida | BA-V11-01 (parcial) |
| CA-V11-04 (sin salida parcial) | Verificable con inspección antes/después; requiere B1 para «directorio de restauración» | BA-V11-01 |
| CA-V11-05 (sin secretos en logs) | Método de detección de nonce/etiqueta no definido | BA-V11-04 |
| CA-V11-07 (memoria O(`chunk_size`)) | **No objetivamente medible** tal como está redactado; sin umbral, herramienta ni cobertura del manifiesto | BA-V11-04 |
| CA-V11-08 (rechazo «con mensaje claro») | **Ambiguo** frente a RF-36/RNF-17; depende de cotas sin fijar | BA-V11-02, BA-V11-06 |
| CA-V11-09 (cambio concurrente) | **No reproducible de forma determinista**; depende de la política de instantánea (v1.1-6) | BA-V11-02, BA-V11-05 |
| CA-V11-10 (archivo vacío) | Verificable en diseño; bloqueado por Seguridad/C1 | — |
| CA-V11-11 (streaming no invocado) | Verificable por inspección estática, pero «inspección» sin procedimiento definido | Menor, documentado aquí |
| RNF-19 («sesión razonable») | **No verificable**; SUPUESTO sin umbral ni CA | BA-V11-09 |

**No se afirma** que ninguno de estos criterios haya pasado. La declaración condicionada de §18 (l. 307) es correcta en lo que cubre e incompleta en lo que omite (BA-V11-02).

---

## 6. Coherencia con v1.0 y con la gobernanza (sin hallazgos)

- **[OBSERVADO]** La v1.1 conserva las 22 secciones y los nombres de v1.0 (l. 6, §22 punto 1, l. 422) y declara RF-01..RF-23 y RNF-01..RNF-13 vigentes (l. 163, 183). La única salvedad declarada es RF-23 (streaming bloqueado), coherente con v1.0 §8 RF-23 y con el dictamen de Seguridad. **Sin contradicción**, salvo el punto de compatibilidad de versiones (BA-V11-03).
- **[OBSERVADO]** El bloqueo de `core/streaming.py`, CA-07 y prueba 9 se mantiene literalmente (l. 41, 87, 266-269, 328, 390, 487) conforme a `SEC-FORMAT-REVIEW.md` §1.2 y §5. La spec no cierra F-01..F-12 ni C-01..C-08: los presenta como propuestas de cierre con responsable (Anexo A/B). **Coherente.**
- **[OBSERVADO]** Ninguna biblioteca se declara verificada; todas son `CANDIDATA A VERIFICAR EN FASE 2` (l. 18, 219-224, 268). Coherente con BRIEF §11 y condición C1.
- **[OBSERVADO]** La publicación en GitHub queda como decisión separada y posterior (l. 302, 444), según `DECISIONS.md` §32. Coherente.
- **[OBSERVADO]** El cambio de alcance proviene del CO (§32) y su especificación precede a cualquier implementación. Coherente con el flujo obligatorio del Departamento.
- **[NO VERIFICADO]** No se han ejecutado pruebas, no se ha verificado biblioteca alguna ni se ha cifrado el directorio del CO. Este acta no cambia ese estado.

---

## 7. Recomendación al PM

1. **Devolver la spec al Spec Writer con los 10 hallazgos numerados**, sin presentarla como aprobada. Añadir un anexo de resolución en el mismo archivo antes de consolidar el plan (norma de revisión con veredicto de ajustes).
2. **Elevar al CO la decisión v1.1-1 (BA-V11-01) antes de congelar CA-V11-01..11 y P-14..P-35.** Mientras esté abierta, marcar esos criterios como «diseñados para B1, no aplicables a B2». Posteriormente, escalar v1.1-3, v1.1-5, v1.1-6 y v1.1-8 (BA-V11-02) por afectar al resultado observable.
3. **Corregir la redacción de los criterios** BA-V11-03 a BA-V11-06: definir versión(es) soportada(s) y compatibilidad con `0x0001`; sustituir `O(chunk_size)` por una métrica con umbral y herramienta; añadir un disparador determinista a P-30; publicar una tabla de clasificación de mensajes de error.
4. **Completar la evidencia** (BA-V11-07/08/09/10): fijar `MAX_FILE_SIZE` de prueba ≥1.3 GB + margen, capturar la línea base de rutas y hashes del origen, aclarar el estatus de RNF-19 y declarar la sustitución de la exclusión de directorios de v1.0/`DECISIONS.md` §38.
5. **Mantener todas las puertas:** la corrección documental no autoriza código. La activación sigue supeditada al dictamen documentado de Seguridad cerrando F-01..F-12 y C-01..C-08, a la verificación real de la biblioteca (C1/C-05), a las decisiones del CO y a F1-05.
6. **Secuencia sugerida:** resolución del anexo → re-revisión BA (solo sobre los hallazgos cerrados) → revisión del CTO → consolidación del PM. No reabrir la revisión de Seguridad hasta que cambie el diseño criptográfico.

---

## 8. Declaración del revisor

Se declara expresamente que, en la elaboración de este acta, **no se ha programado, instalado, cifrado, descifrado ni ejecutado prueba alguna**; no se ha modificado la spec v1.1, la spec v1.0, el BRIEF, el dictamen de Seguridad ni `DECISIONS.md`. El análisis es documental y contrasta citas de los cinco documentos leídos. Este acta **no aprueba alcance, no autoriza implementación, no declara tecnología verificada y no sustituye la aprobación explícita del CO (F1-05)**.

Cierre: **REQUIERE AJUSTES** — 10 hallazgos (1 ALTO, 5 MEDIO, 4 BAJO); cobertura funcional completa del requisito del CO; verificabilidad y estabilidad de la decisión de formato pendientes.
