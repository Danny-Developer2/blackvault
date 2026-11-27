# BLACKVAULT — Revisión del Business Analyst (FASE 1b, incremento v1.2)

- **Documento:** `docs/reviews/V12-BA-REVIEW.md`.
- **Revisor:** Business Analyst — Departamento de Ingeniería (Hermes).
- **Fecha:** 2026-11-27 (CST, UTC-06:00).
- **Régimen:** **SOLO LECTURA.** No se ha programado, instalado, cifrado ni ejecutado prueba alguna; no se han modificado spec, actas, `DECISIONS.md`, barreras ni decisiones. Único archivo escrito en el repositorio: **el presente acta**.
- **Documento revisado:** `docs/spec/BLACKVAULT-V1.2-SPEC.md` (494 líneas, leído íntegramente).
- **Contraste leído íntegramente:** `DECISIONS.md` (puntos 14 y 15, líneas 46-47) y `docs/reviews/V11-SEC-FINAL-CLOSURE.md` (164 líneas). Contraste puntual: `docs/spec/BLACKVAULT-V1.1-SPEC.md` (§14.1 líneas 283-291, §15.4 líneas 315-328) y `docs/reviews/V11-BA-REVIEW.md` (formato y severidades de la revisión BA anterior).
- **Alcance del revisor:** cobertura del requisito del CO (`DECISIONS.md:46-47`): aceptar todo tipo de archivo en `[01]`/`[02]` **y en carpetas**, con error de espacio claro y decisiones D-1/D-2 ya cerradas; verificabilidad de los criterios; coherencia con el cierre de Seguridad y con la gobernanza. La viabilidad criptográfica y la arquitectura se remiten al CTO y a Seguridad.
- **Convenciones:** **[OBSERVADO]** = cita literal de un documento leído o dato verificado en disco. **[SUPUESTO]** = interpretación del revisor, no confirmada por el CO. **[NO VERIFICADO]** = afirmación que no puede sostenerse con evidencia en este acta. **[IMPACTO]** = consecuencia para la cobertura o la verificabilidad.

---

## 1. Veredicto

> ## **REQUIERE AJUSTES**

La spec v1.2 **sí cubre en lo funcional el requisito nuevo del CO**: `[01]`/`[02]` aceptan cualquier tipo y tamaño de archivo mediante el pipeline v2 sin acumular el payload en memoria (§3, §6.1, RF-V12-01..06), las carpetas `[10]`/`[11]` se conservan con regresión obligatoria para videos grandes (CA-V12-04, P-V12-04), y el error de espacio adquiere clase y mensaje propios, separados de formato y de autenticidad (§7.4, §14.1, RF-V12-10/11, CA-V12-10). Respeta además las fijaciones SF-1..SF-5, el bloqueo de implementación, la prohibición de declarar tecnología verificada y la publicación separada. No hay contradicción sustantiva con `V11-SEC-FINAL-CLOSURE.md`.

**No se aprueba en su forma actual por una razón principal y tres secundarias:**

1. **El CO ya cerró D-1 y D-2 en `DECISIONS.md:47` (punto 15), y la spec no lo refleja.** La spec las presenta como «decisiones pendientes» y como «PROPUESTA SUJETA A VALIDACIÓN / A DICTAMEN» (l. 20, 178, 211, 235, 305, 440, 462, 487-488), vuelve a preguntar al CO lo que el CO ya respondió y no cita en ningún momento el punto 15 (BA-V12-01). El expediente es explícito: `DECISIONS.md:47` fija `.bvault` para v2 individual con `.enc` reservado a v1 (D-1) y la guarda por defecto ≈2× + 64 MiB con variable de entorno opcional hasta mínimo 1.0 (D-2), con único residual —el dictamen de Seguridad— legítimamente abierto. **[OBSERVADO]** `DECISIONS.md` fue actualizado a las 15:03, después de la spec (14:49): la spec quedó desfasada respecto del cierre del CO.
2. **[SUPUESTO]** `Photos-1-005` es una carpeta de 1326 archivos (l. 37, 39, 409), pero `P-V12-REAL` no identifica la opción de menú que la procesa, y el objetivo de la l. 17 la mezcla con «cualquier otro archivo» de `[01]`/`[02]` (BA-V12-02).
3. Los criterios de memoria (RNF-V12-01, CA-V12-02, CA-V12-08) no tienen procedimiento de medición reproducible: el comando de §19.1 mide el arranque del CLI interactivo, no la operación (BA-V12-03).
4. La variable de entorno de D-2 queda como «p. ej.», sin fijar, y las fixtures de tipos de archivo no se definen, lo que impide ejecutar CA-V12-10/11 y CA-V12-03 de forma determinista (BA-V12-04, BA-V12-06).

Los ajustes son **locales y documentales**: no exigen reescribir la spec, reabrir el alcance aprobado ni modificar el formato congelado. Ningún hallazgo autoriza a iniciar implementación.

---

## 2. Matriz de cobertura del requisito del CO (`DECISIONS.md:46-47` → spec v1.2)

| # | Componente del requisito del CO | Sección(es) de la v1.2 | Estado | Observación |
|---|---|---|---|---|
| 1 | `[01]`/`[02]` aceptan todo tipo de archivo, sin filtro por extensión ni contenido | §3 (l. 97), §6.1 (l. 121), RF-V12-01 (l. 172), CA-V12-03 (l. 338), P-V12-03 (l. 394) | CUMPLE | El rechazo real se atribuye a espacio, no a tipo (l. 18, 39). No se introduce sniffing. |
| 2 | Sin límite de 64 MiB: mismo pipeline v2, `kind = 0x01`, SF-1..SF-5 intactas | «Estado real» (l. 40), §7.1/7.2 (l. 144-148), RF-V12-02/03/04 (l. 173-175), §10.3 (l. 216-231), §15.4 (l. 303) | CUMPLE (diseño) | **[NO VERIFICADO]** en ejecución; supeditado al dictamen NS-1..NS-4 y a la puerta operativa. |
| 3 | Carpetas `[10]`/`[11]`, incluido `Photos-1-005` (1326 archivos, 5.1 GiB, 0 symlinks) | «Estado real» (l. 37-39), §6.1 (l. 127), RNF-V12-04 (l. 194), CA-V12-04 (l. 339), §19.3 (l. 409) | CUMPLE* | *Cubierta como **regresión** de una capacidad ya aprobada. `P-V12-REAL` no nombra la opción de menú (BA-V12-02). |
| 4 | Error de espacio claro, distinto de formato/cota y de autenticidad | «Estado real» (l. 39), §7.4 (l. 156-158), RF-V12-10/11 (l. 181-182), §14.1 (l. 274-281), CA-V12-10 (l. 345), P-V12-10 (l. 401) | CUMPLE | Clase nueva con requerido/disponible/acción; **[NO VERIFICADO]** y texto sujeto a NS-1. |
| 5 | **D-1 cerrada por el CO:** `.bvault` para v2 individual, `.enc` reservado a v1 | `DECISIONS.md:47` vs spec l. 20, 164, 178, 235, 306, 487 | **NO CUMPLE** | La spec la reproduce como adopción propia «sujeta a validación» y la lista como pendiente (BA-V12-01). |
| 6 | **D-2 cerrada por el CO:** default ≈2× + 64 MiB + factor opcional mínimo 1.0 (residual: Seguridad) | `DECISIONS.md:47` vs spec l. 21, 184, 305, 488 | PARCIAL | El producto está decidido; la spec re-pregunta si se admite. Solo NS-2 sigue abierta (BA-V12-01, BA-V12-06). |
| 7 | Verdad física del disco: con 2.5 GiB (1.8 GiB hoy) no es posible cifrar 5.1 GiB | «Estado real» (l. 38), §2 (l. 87), §5.8 (l. 112), R-1 (l. 313), CA-V12-12 (l. 347), §19.3 (l. 410) | CUMPLE | La herramienta no simula capacidad; prueba real marcada PENDIENTE. |
| 8 | Bloqueo de Seguridad, sin código, sin tecnología verificada, publicación separada | Encabezado (l. 4), «Regla de bloqueo» (l. 45-47), §11 (l. 245-248), §15.2 (l. 293-294), §20 (l. 435-440), §22 (l. 467-479) | CUMPLE | Coherente con `V11-SEC-FINAL-CLOSURE.md` §1.2, §2.6 y §5 R-1. Sin hallazgos. |
| 9 | Criterios medibles, plan de pruebas y evidencia exigida | §18 (l. 332-350), §19.1-19.4 (l. 354-431) | PARCIAL | Verificabilidad incompleta en memoria, fixtures y factor (BA-V12-03/04/05/06). |

**Resumen: 6 CUMPLE · 2 PARCIAL · 1 NO CUMPLE sobre 9 componentes.** La cobertura funcional es completa; la falla está en la gobernanza de decisiones y en la verificabilidad de algunos criterios.

---

## 3. Hallazgos numerados

Severidad: **ALTO** = afecta a una decisión del CO ya cerrada o a la puerta de gobernanza; **MEDIO** = afecta a un CA o a la trazabilidad del requisito; **BAJO** = precisión o evidencia.

### BA-V12-01 — ALTO — D-1 y D-2 están cerradas por el CO y la spec las trata como decisiones abiertas

- **[OBSERVADO]** `DECISIONS.md:47` (punto 15): «Decisiones v1.2 del CO: (D-1) archivos individuales v2 usan extensión `.bvault`; `.enc` queda reservado a v1; (D-2) guarda de espacio por defecto ≈2× + 64 MiB, con variable de entorno opcional para reducir el factor hasta un mínimo de 1.0, sujeta a dictamen de Seguridad.»
- **[OBSERVADO]** La spec l. 20 rotula la extensión como «PROPUESTA SUJETA A VALIDACIÓN (véase §10.4 y decisión pendiente D-1)»; l. 178 «[PROPUESTA SUJETA A VALIDACIÓN — decisión adoptada en esta spec; D-1]»; l. 235 «decisión adoptada en esta spec»; l. 487 pregunta «¿`.bvault` o `.enc`?» y recomienda `.bvault`.
- **[OBSERVADO]** La spec l. 21 y l. 184 etiquetan D-2 como propuesta a dictamen; l. 488 pregunta «¿Se admite un factor por entorno con mínimo 1.0?» y recomienda aprobarlo. El §20 l. 440 condiciona la puerta operativa a «`DECISIONS.md` debe registrar D-1..D-4», y el §21 l. 462 a «resolver D-1..D-4»: D-1 y D-2 **ya están registradas/resueltas**.
- **[OBSERVADO]** Búsqueda en la spec: no aparece ninguna cita al punto 15 ni a `DECISIONS.md:47`; solo se cita el punto 14 (`DECISIONS.md:46`, l. 7, 30). La sustancia de D-1 coincide (`.bvault`), y la de D-2 coincide en default, mínimo y sujeción a Seguridad: el defecto es de **estatus y trazabilidad**, no de contenido.
- **[IMPACTO]** La spec pide al CO una decisión ya tomada, contradice el principio de `spec-writer` de no presentar decisiones cerradas como pendientes y deja la puerta operativa redactada como si D-1/D-2 aún no estuvieran resueltas. Un PM podría interpretar que debe volver a escalarlas.
- **[SUPUESTO]** El desfase se debe a que `DECISIONS.md` se actualizó 14 minutos después de cerrar la spec (15:03 frente a 14:49). No debe presumirse que el CO reconsideró su decisión.
- **Corrección requerida:** marcar D-1 como **CERRADA por CO (`DECISIONS.md:47`)** y D-2 como **CERRADA en producto por CO con único residual NS-2 (dictamen de Seguridad)**; retirar ambas de «Decisiones pendientes»; sustituir las etiquetas «PROPUESTA SUJETA A VALIDACIÓN» de l. 20/178/235 por «DECISIÓN DEL CO YA REGISTRADA»; citar `DECISIONS.md:47` en §2, §10.4, §14.1, §20 y §22; dejar D-3..D-8 como pendientes legítimas.

### BA-V12-02 — MEDIO — `P-V12-REAL` no identifica la operación para una carpeta de 1326 archivos

- **[OBSERVADO]** «Estado real verificado» l. 37: `find … -type f | wc -l` → `1326`, `du -sh` → `5.1G`, `find … -type l | wc -l` → `0`; l. 39 atribuye el rechazo a `folder_service.py:55-66`, es decir, a la guarda de la vía de carpetas.
- **[OBSERVADO]** §19.3 l. 409: «`P-V12-REAL`: cifrar `<HOME>/Downloads/Photos/Photos-1-005` (1326 archivos, 5.1 GiB, 0 symlinks) y verificar con `[06]`», sin indicar `[10] Encrypt Folder` / `[11] Decrypt Folder`.
- **[OBSERVADO]** El objetivo de la l. 17 enumera «`Photos-1-005` … **y cualquier otro archivo**, cualquiera su tipo y tamaño» en una sola frase, mezclando el contenedor de carpeta con los archivos individuales de `[01]`/`[02]`.
- **[IMPACTO]** La prueba real del CO puede ejecutarse por la vía equivocada o no ejecutarse porque nadie declare la opción. La cobertura de carpetas existe (CA-V12-04, P-V12-04), pero la trazabilidad del caso real no cierra.
- **[SUPUESTO]** La intención es que `Photos-1-005` se procese con `[10]`/`[11]` y que el beneficio de `[01]`/`[02]` se demuestre con los fixtures individuales de §19.2. Debe escribirse explícitamente.

### BA-V12-03 — MEDIO — Criterios de memoria sin procedimiento de medición reproducible

- **[OBSERVADO]** RNF-V12-01 (l. 191): `RSS_pico ≤ 4 × chunk_size + 64 MiB` «medir con `/usr/bin/time -l` (macOS) o `-v` (Linux)»; CA-V12-02 (l. 337) y CA-V12-08 (l. 343) repiten el umbral y exigen valor observado.
- **[OBSERVADO]** §19.1 paso 3 (l. 377): `/usr/bin/time -l PYTHONPATH=src .venv/bin/python -m blackvault 2>&1 | grep 'maximum resident set size'`. Esa orden abre el menú interactivo y mide el arranque del proceso, **no** el cifrado/descifrado/verificación de 200 MiB o 1.3 GiB.
- **[OBSERVADO]** §10.1 l. 206 anuncia un «hook determinista de prueba … inyectado en la capa de servicios», pero §19 no describe cómo inyectarlo ni cómo automatizar `[01]`/`[02]`/`[06]`. La v1.1 sí había resuelto este punto con umbral, herramienta, comando y valor observado (RNF-14 / CA-V11-07).
- **[IMPACTO]** «RSS plano» y «sin materialización en RAM» quedan como afirmaciones autocertificadas: no hay forma de reproducir o comparar la medición entre ejecuciones.
- **[SUPUESTO]** Se pretende reutilizar el hook de v1.1 con un entrypoint no interactivo. Debe definirse en §19.1 (comando, fixture y punto de inyección), no mencionarse solo en arquitectura.

### BA-V12-04 — BAJO — Fixtures de ISO/ZIP/HEIC/MP4 sin definir para CA-V12-03

- **[OBSERVADO]** CA-V12-03 (l. 338) y P-V12-03 (l. 394) exigen aceptar «binarios, ISO, ZIP, HEIC y MP4, incluido al menos uno >64 MiB».
- **[OBSERVADO]** §19.1 (l. 363-366) solo genera `bv-v12-200m.bin` y `bv-v12-1300m.bin` con `mkfile -n`; no hay comando ni procedimiento para las cinco clases de contenido, y el único >64 MiB es un archivo de ceros.
- **[IMPACTO]** El criterio de «sin filtro por tipo» no es reproducible tal como está redactado, aunque el diseño (l. 97, 133) sea correcto.
- **[SUPUESTO]** Al no haber sniffing, basta un archivo renombrado con cada extensión. Debe declararse, o generarse una fixture mínima válida, en §19.1.

### BA-V12-05 — BAJO — Trazabilidad de la tabla de mensajes y de la matriz CA↔pruebas

- **[OBSERVADO]** La tabla §14.1 de v1.1 tenía una cuarta columna «Criterios / pruebas» (v1.1 l. 285-289); la de v1.2 (l. 274-279) la elimina, de modo que la clase nueva «Espacio insuficiente» no queda enlazada allí a CA-V12-10.
- **[OBSERVADO]** §19.2 P-V12-12 (l. 403) cita «F-07», un identificador de hallazgo de Seguridad de v1.1, no un CA de v1.2; y §19.4 referencia `P-V12-REAL`, definido en §19.3 y no en la tabla de casos de §19.2.
- **[IMPACTO]** Revisores y QA deben reconstruir la correspondencia. Es precisión documental; no afecta al diseño.

### BA-V12-06 — MEDIO — Variable de entorno de D-2 sin fijar

- **[OBSERVADO]** RF-V12-13 (l. 184): «p. ej. `BLACKVAULT_SPACE_FACTOR`»; el «p. ej.» deja el nombre abierto. §14.1 (l. 278) exige mostrar «factor actual F» en el mensaje, y CA-V12-10/11 (l. 345-346) exigen probar el factor con valores 2.0 y 1.0.
- **[OBSERVADO]** §20 Fase 3 (l. 442) fija «extensión, `entry_count = 0`, contrato de verificación streaming y texto del error de espacio», pero **no** el nombre de la variable ni el mecanismo de configuración.
- **[IMPACTO]** Sin nombre ni mecanismo cerrados no puede escribirse el comando de prueba de CA-V12-10/11 ni verificarse el rechazo de valores <1.0.
- **[SUPUESTO]** Se adoptará el nombre sugerido. Debe decidirse en Fase 3 y registrarse con D-2, sin reabrir la decisión del CO (el CO ya aprobó la existencia de la variable; solo falta su concreción técnica).

---

## 4. Coherencia con el cierre de Seguridad y con las fijaciones (sin hallazgos sustantivos)

- **[OBSERVADO]** `V11-SEC-FINAL-CLOSURE.md` §1.1 cierra 5/5 hallazgos y 8/8 condiciones; §1.2 autoriza activar streaming para `[10]`/`[11]` y declara expresamente fuera de esa autorización la publicación y la operación real sobre fotos. La spec l. 293-294 reconoce que esa aprobación **no** cubre la extensión a `[01]`/`[02]` y somete NS-1..NS-4 a nuevo dictamen. **Coherente.**
- **[OBSERVADO]** Las fijaciones SF-1..SF-5 se reproducen sin cambios en la spec l. 216-231 y l. 303 (nonce global 32+64, presupuesto 2^32 y reserva atómica, commit HKDF desde clave maestra, `header_len = 78` derivado con prohibición del literal 69, manifiesto en flujo con `metadata_len = 0`). Concuerdan con v1.1 §15.4 l. 321-326 y con `V11-SEC-FINAL-CLOSURE.md` §2.1/§2.5/§2.6. **Sin contradicción.**
- **[OBSERVADO]** El residual R-1 de `V11-SEC-FINAL-CLOSURE.md` §5 ([06] materializa el contenedor en RAM) se ataca explícitamente en la spec con NS-4, RF-V12-08, CA-V12-08 y P-V12-08. **Coherente**, y no cierra el residual por sí misma.
- **[OBSERVADO]** La spec mantiene el mensaje uniforme de autenticidad (l. 277, 298) y la tabla de tres clases más la nueva, sin convertir el error de espacio en oráculo criptográfico (l. 281, 289). **Coherente** con C-08 y con la recomendación 4 de CTO del cierre, supeditada a NS-1.
- **[OBSERVADO]** Ninguna biblioteca se declara verificada: todas quedan como CANDIDATA A VERIFICAR EN FASE 2 (l. 69, 245-247, 329). **Coherente.**

---

## 5. Criterios no verificables o verificables solo de forma condicionada

| Criterio / requisito | Situación | Hallazgo |
|---|---|---|
| CA-V12-02, CA-V12-08 (RSS plano / sin materialización) | **No reproducibles**: el comando de §19.1 mide el arranque del CLI, no la operación | BA-V12-03 |
| CA-V12-03, P-V12-03 (ISO/ZIP/HEIC/MP4) | **No reproducibles**: sin fixtures definidas en §19.1 | BA-V12-04 |
| CA-V12-10, CA-V12-11 (factor y mensaje de espacio) | Condicionados: nombre de variable sin fijar; además requieren NS-1/NS-2 y espacio controlado | BA-V12-01, BA-V12-06 |
| CA-V12-11, CA-V12-12 (5.1 GiB, ≈10.3/≈5.2 GiB) | Verificables en diseño; **bloqueados por R-1** (1.8 GiB libres). CA-V12-12 es comprobación documental, no ejecución | — (PENDIENTE declarado) |
| P-V12-REAL (carpeta real) | **PENDIENTE** por falta de espacio; correctamente no afirmado. Falta nombrar `[10]`/`[11]` | BA-V12-02 |
| CA-V12-04, CA-V12-07, CA-V12-13, CA-V12-14, CA-V12-15 | Verificables en diseño con procedimiento descrito; bloqueados por las puertas de Seguridad/CO | — |
| D-1, D-2 como «decisiones pendientes» | **No verificables como pendientes**: el CO las cerró en `DECISIONS.md:47` | BA-V12-01 |

**No se afirma que ningún criterio haya pasado.** La declaración de §18 (l. 334) es correcta al condicionar la ejecución a dictamen, autorización, bibliotecas y espacio, e incompleta al no reflejar que D-1/D-2 ya están cubiertas por esa autorización general.

---

## 6. Recomendación al PM

1. **Devolver la spec al Spec Writer con los 6 hallazgos numerados**, sin presentarla como aprobada. Añadir un anexo de resolución **en el mismo archivo** antes de consolidar el plan (norma de revisión con veredicto de ajustes).
2. **Corregir primero BA-V12-01:** rotular D-1 y D-2 como cerradas por el CO en `DECISIONS.md:47`, citar esa línea en §2/§10.4/§14.1/§20/§22, y dejar **únicamente NS-2 (dictamen de Seguridad)** como residual de D-2. No reescalar D-1/D-2 al CO. Mantener D-3..D-8 como pendientes legítimas; no registrar D-5 (autorización) ni D-7 (publicación) como concedidas.
3. **Aclarar BA-V12-02:** declarar que `Photos-1-005` se procesa por `[10]`/`[11]` (regresión de carpeta) y que los fixtures individuales de §19.2 cubren `[01]`/`[02]`; separar ambas frases en el objetivo de la l. 17.
4. **Hacer ejecutables los criterios** (BA-V12-03/04/06): definir en §19.1 el entrypoint no interactivo y el punto de inyección del hook para medir RSS con `/usr/bin/time -l`, las fixtures de los cinco tipos de archivo y el nombre/mecanismo de la variable de factor, fijándolo en Fase 3 sin reabrir la decisión del CO.
5. **Ajustar la trazabilidad** (BA-V12-05): restaurar la columna «Criterios / pruebas» en la tabla §14.1, sustituir «F-07» por el CA-V12 correspondiente e incluir `P-V12-REAL` en la tabla de casos de §19.2.
6. **Mantener todas las puertas:** la corrección documental **no** autoriza código. Siguen siendo bloqueantes el dictamen de Seguridad sobre NS-1..NS-4 y la extensión a `[01]`/`[02]`, la autorización operativa, la verificación real de bibliotecas, la liberación de espacio para P-V12-REAL y la autorización expresa separada para GitHub.
7. **Secuencia sugerida:** anexo de resolución → re-revisión BA **solo sobre los hallazgos cerrados** → revisión del CTO → dictamen de Seguridad → consolidación del PM. No reabrir la revisión de Seguridad mientras SF-1..SF-5 permanezcan intactas.

---

## 7. Declaración del revisor

Se declara expresamente que, en la elaboración de este acta, **no se ha programado, instalado, cifrado, descifrado ni ejecutado prueba alguna**; no se han modificado la spec v1.2, las specs v1.1/v1.0, el BRIEF, `DECISIONS.md`, el cierre de Seguridad ni ningún acta previa. El análisis es documental y contrasta citas literales de los cinco documentos leídos; los datos de disco citados en la spec se tratan como **[OBSERVADO en la spec]**, no como una verificación realizada por este revisor. Este acta **no aprueba alcance, no autoriza implementación, no declara tecnología verificada, no cierra decisiones ni sustituye la aprobación del CO**.

**Cierre: REQUIERE AJUSTES — 6 hallazgos (1 ALTO, 3 MEDIO, 2 BAJO); cobertura funcional completa del requisito del CO; desfase en el estatus de D-1/D-2 y verificabilidad parcial de los criterios de memoria, fixtures y factor de espacio.**
