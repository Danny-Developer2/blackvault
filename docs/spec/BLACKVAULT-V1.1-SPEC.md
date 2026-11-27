# BLACKVAULT — Especificación funcional y técnica del incremento v1.1 (streaming autenticado y carpetas)

**Documento:** `docs/spec/BLACKVAULT-V1.1-SPEC.md`
**Estado:** PROPUESTA DE FASE 1 — EN REVISIÓN (reelaborada tras las revisiones BA y CTO e incorporando las fijaciones obligatorias del dictamen de Seguridad `V11-SEC-DESIGN-DECISION.md`). No aprueba alcance; **NO autoriza implementación**; no declara tecnología verificada (todas las bibliotecas son **CANDIDATA A VERIFICAR EN FASE 2**) y no sustituye la aprobación explícita del CO (puerta F1-05).
**Fecha:** 2026-11-27
**Predecesora:** `docs/spec/BLACKVAULT-SPEC.md` (v1.0, 22 secciones). Esta especificación conserva la numeración y los nombres de sus 22 secciones y añade únicamente el incremento v1.1.
**Reelaboración:** versión que incorpora las resoluciones de `docs/reviews/V11-BA-REVIEW.md` (BA-V11-01..10) y `docs/reviews/V11-CTO-ARCHITECTURE.md` (CTO-1..5), ejecuta la decisión ya tomada por el CO en `DECISIONS.md` puntos 10 y 11, e **incorpora las fijaciones obligatorias del dictamen de Seguridad** `docs/reviews/V11-SEC-DESIGN-DECISION.md` §2 y §3 y las decisiones v1.1-2..8 ya registradas en `DECISIONS.md`. El detalle está en el **ANEXO D** (sección D.3) y en la **§15.4** (al final del documento).

## Control y régimen del documento

| Concepto | Valor |
|---|---|
| Incremento | v1.1 — modo streaming autenticado y soporte de carpetas. |
| Solicitante | CO, cambio de alcance registrado en `DECISIONS.md` §31-32 (punto 9). |
| Objetivo concreto | Cifrar `<HOME>/Downloads/Photos/Photos-1-001` (directorio, 708 archivos, 1.3 GB). |
| Decisión del CO ya confirmada | Ampliar la herramienta con streaming autenticado y carpetas, **en lugar de** dividir en partes o cifrar archivo por archivo (punto 9). |
| **Formato de salida — decisión CERRADA** | El CO eligió **B1: contenedor único `.bvault` con manifiesto cifrado**, sobre el árbol espejo (`DECISIONS.md` punto 10 / §33). La decisión v1.1-1 queda **CERRADA**: **todos** los criterios de aceptación y las pruebas se escriben para B1. B2 se conserva únicamente como alternativa **descartada con evidencia de la decisión**; ya no condiciona CA ni prueba alguna. |
| **Sustitución de la exclusión v1.0** | La exclusión de directorios completos de spec v1.0 §6.2 y `DECISIONS.md` §38 queda **supernumerada y sin efecto** por `DECISIONS.md` §32 (punto 9) y punto 11. Los directorios completos entran en alcance en v1.1. Véase §3 y §6.2. |
| Modalidad de trabajo | Solo documentación. No se ha programado, instalado ni modificado código en este incremento. |
| Bloqueo criptográfico | **Streaming sigue bloqueado.** El dictamen vigente `V11-SEC-DESIGN-DECISION.md` cerró **en diseño** F-01, F-02, F-06, F-08, F-09, F-10, F-11 y C-02; permanecen **abiertos por evidencia, registro o aprobación** F-03, F-04, F-05, F-07, F-12 y C-01, C-03, C-04, C-05, C-06, C-07, C-08. No se implementa mientras subsista cualquiera de ellos ni la puerta F1-05. Esta spec no cierra ningún hallazgo ni condición por sí misma. |
| Bibliotecas | Ninguna biblioteca nueva se declara verificada. Todas las candidatas se marcan **CANDIDATA A VERIFICAR EN FASE 2**. No se ha instalado nada. |
| Evidencia | Solo documental y de lectura de disco. No se han ejecutado pruebas criptográficas, de integridad, de rendimiento ni de crash-consistency. |

## Fuentes consultadas (sin modificarlas)

1. `docs/spec/BRIEF.md` — requisitos confirmados, gobernanza, 13 pruebas obligatorias.
2. `docs/spec/BLACKVAULT-SPEC.md` — spec v1.0, 22 secciones, convenciones de etiquetado, RF-01 a RF-23, RNF-01 a RNF-13, CA-01 a CA-15, decisiones 1 a 6.
3. `docs/design/F2-STREAMING-FORMAT.md` — diseño del formato autenticado (operación única y streaming), cotas, reglas de fallo, contratos de capas.
4. `docs/reviews/SEC-FORMAT-REVIEW.md` — dictamen **APROBADO CON CONDICIONES**, 12 hallazgos F-01 a F-12 y 8 condiciones C-01 a C-08; decisión operativa: *streaming NO PUEDE implementarse todavía*.
5. `DECISIONS.md` — resolución bajo autorización general (puntos 1-8), umbral de 64 MiB, cambio de alcance v1.1 (punto 9), decisión de formato B1 (punto 10) y sustitución de la exclusión (punto 11).
6. `docs/reviews/V11-BA-REVIEW.md` — revisión BA con 10 hallazgos BA-V11-01..10 (leído íntegramente, sin modificar).
7. `docs/reviews/V11-CTO-ARCHITECTURE.md` — revisión de arquitectura con 5 incidencias CTO-1..5 (leído íntegramente, sin modificar).
8. `docs/reviews/V11-SEC-DESIGN-DECISION.md` — dictamen de Seguridad sobre el diseño corregido (**IMPLEMENTACIÓN DE STREAMING APROBADA CON CONDICIONES**), secciones 1 a 3 y 6 leídas íntegramente, sin modificar; impone las fijaciones obligatorias incorporadas en esta reelaboración.

## Estado real verificado en disco

- [REQUISITO CONFIRMADO — HALLAZGO VERIFICADO] La ruta `<HOME>/Downloads/Photos/Photos-1-001` existe y es un directorio. Comando ejecutado en modo solo lectura: `ls -ld <HOME>/Downloads/Photos/Photos-1-001` → `drwx------@ 710 ing_juan staff ... Photos-1-001`.
- [REQUISITO CONFIRMADO — HALLAZGO VERIFICADO] `find <HOME>/Downloads/Photos/Photos-1-001 -type f | wc -l` → `708`.
- [REQUISITO CONFIRMADO — HALLAZGO VERIFICADO] `du -sh <HOME>/Downloads/Photos/Photos-1-001` → `1.3G`.
- [REQUISITO CONFIRMADO — HALLAZGO VERIFICADO] `find ... -type d | wc -l` → `1` (directorio plano, sin subdirectorios); `find ... -type l | wc -l` → `0` (sin enlaces simbólicos).
- [REQUISITO CONFIRMADO — HALLAZGO VERIFICADO] El archivo mayor mide 10 709 740 bytes (≈10,2 MiB), cifrado por `stat -f '%z %N'`. Extensiones observadas: PNG, jpg, JPG, MP4, HEIC, heic, WEBP, png.
- [REQUISITO CONFIRMADO — CONSECUENCIA TÉCNICA] Ningún archivo individual supera el umbral de 64 MiB (`DECISIONS.md` §8 y §39), por lo que el modo de operación única de v1 podría tratarlos uno a uno. El CO **rechazó expresamente** esa vía y eligió streaming y carpetas (`DECISIONS.md` §32). Con **B1 cerrada** (punto 10), un contenedor único de 1.3 GB sí exige streaming: esta es la dependencia funcional central del incremento y ya no es condicional.
- [REQUISITO CONFIRMADO] Esta reelaboración modifica únicamente `docs/spec/BLACKVAULT-V1.1-SPEC.md`. No se han modificado BRIEF, spec v1.0, actas de revisión ni `DECISIONS.md`.

## Regla de bloqueo (no negociable)

[REQUISITO CONFIRMADO] Esta spec **no autoriza implementación**. El dictamen de Seguridad vigente es `docs/reviews/V11-SEC-DESIGN-DECISION.md` (**IMPLEMENTACIÓN DE STREAMING APROBADA CON CONDICIONES**): disipa la duda criptográfica de *diseño*, pero la duda de *evidencia* mantiene la barra. `core/streaming.py` permanece sin funcionalidad y sin invocación desde CLI, servicio ni prueba; CA-07 y la prueba 9 siguen en SKIP; la batería de referencia desechable de Fase 2 es la única actividad anticipable y se ejecuta **fuera del producto** (CTO-3). El dictamen cerró **en diseño** **F-01, F-02, F-06, F-08, F-09, F-10, F-11** y la condición **C-02**. Permanecen **ABIERTOS por evidencia, registro o aprobación**: **F-03, F-04, F-05, F-07, F-12** y **C-01, C-03, C-04, C-05, C-06, C-07, C-08** (dictamen §4, §5 y §6). El bloqueo se mantiene mientras subsista cualquiera de esas condiciones y la puerta F1-05. Ninguna sección de este documento se interpreta como autorización para escribir código, instalar dependencias ni ejecutar la batería de pruebas del producto. **Esta reelaboración documental no cierra ningún hallazgo F ni ninguna condición C por sí misma: eso compete exclusivamente a Seguridad; se limita a reflejar el cierre formal que el dictamen ya emitió.**

## Qué es nuevo en v1.1 frente a v1.0

| # | Novedad | Estado en v1.0 | Estado en esta v1.1 (reelaborada) |
|---|---|---|---|
| 1 | Modo streaming autenticado para archivos grandes | Bloqueado, espacio reservado, CA-07 y prueba 9 en SKIP | Diseño de cierre propuesto; **sigue bloqueado** hasta F-01..F-12 y C-01..C-08 |
| 2 | Cifrado recursivo de carpetas | Excluido como SUPUESTO (§6.2 de v1.0, §38 de DECISIONS) | **En alcance por decisión del CO** (punto 9); la exclusión v1.0 queda supernumerada (punto 11) |
| 3 | Contenedor `.bvault` con manifiesto autenticado | No existía | **B1 CERRADA por el CO** (punto 10): contenedor único con manifiesto cifrado; B2 descartada con evidencia |
| 4 | Construcción de nonce publicada | XOR propia, marcada como pendiente | **División confirmada por el dictamen**: 32 bits aleatorios + 64 bits de contador = 96 bits = 12 bytes (NIST SP 800-38D §8.2.1). **Corrección material:** el contador es **global y monótono por clave, nunca reiniciado por operación**; `R` es solo defensa en profundidad. Con `R` por operación la cota sería `q²/2^33`, inaceptable. Retiradas definitivamente la opción 64+64 y la forma `base XOR (0||i)` |
| 5 | Separación de clave para el commit | Misma clave con nonce reservado | HKDF con dominio separado (F-02), **cerrado en diseño por el dictamen**: `K_commit = HKDF-Expand(PRK, "BLACKVAULT/COMMIT/v1" || key_id || H_stream, 32)`, PRK = clave maestra (nunca `key_id`), uso exclusivo para `commit_tag` |
| 6 | Presupuesto de invocaciones GCM por clave | No definido | **2^32 invocaciones por clave** = `min(2^64, 2^32)`; rotación anticipada con margen; invocación del commit contabilizada y `K_commit` contabilizada aparte; reserva atómica crash-safe con `fsync` y quema de rangos (F-04/C-01, **abierta por evidencia**) |
| 7 | Cotas de DoS y espacio libre | Cotas propuestas sin verificar | Verificación previa de espacio (~2× volumen + margen) y cotas tempranas (F-05, F-06) |
| 8 | Semántica del registro de compromiso | Ambigua | «Prueba de completitud de la secuencia», no key commitment (F-08) |
| 9 | Rechazo estricto de `flags` | Bits reservados sin rechazo explícito | Máscara estricta (F-09) |
| 10 | AAD desde bytes leídos | Parcial (solo modo único) | Extendido a `H_stream` y `M_commit` (F-10) |
| 11 | Regla de umbral cifrado/descifrado | Umbral operativo de 64 MiB | El umbral solo enruta en cifrado; el descifrado usa `flags` autenticado (F-11) |
| 12 | Criterios y pruebas adversariales | 13 pruebas + 15 CA | 13 pruebas originales más streaming y carpetas, con CA nuevos |
| 13 | Compatibilidad de versiones | Solo `0x0001` | `0x0002` para ambos modos nuevos; lectura de `.enc` v1 con analizador separado, sin degradación ni auto-conversión (BA-V11-03, CTO-5) |
| 14 | Clasificación de mensajes de error | No tabulada | Tabla §14.1: formato/cota → mensaje operativo; autenticidad → mensaje uniforme (BA-V11-06) |
| 15 | Medición de memoria y manifiesto | `O(chunk_size)` asintótico | Métrica con umbral, herramienta y valor observado; CA específico para el manifiesto de 708 entradas (BA-V11-04) |
| 16 | `header_len` derivado | No existía (literal 69 vetado) | **78 bytes** derivados de la única serialización canónica: `8+2+1+1+1+16+1+12+4+8+4+8+8+4`; **prohibido el literal 69** (CTO-2/F-06, cerrado en diseño) |
| 17 | Manifiesto en el flujo de chunks | No existía | Manifiesto **dentro del flujo de chunks**, nunca en `metadata` (`metadata_len = 0`) — fijación del dictamen §2.4 |
| 18 | Decisiones v1.1-2..8 registradas | Pendientes | Ya registradas en `DECISIONS.md` (Nivel 2): umbral 64 MiB, sin metadatos FS, opciones [10]/[11], rechazo de symlinks, política de instantánea, publicación separada y cotas (`chunk_size` 1 MiB, `MAX_CHUNK_SIZE` 64 MiB, `MAX_ENTRIES` 100000, ruta 4096, `MAX_FILE_SIZE ≥ 1.3 GB`, espacio ~2×) |

## Convenciones de etiquetado

- **[REQUISITO CONFIRMADO]** — Procede del BRIEF, de `DECISIONS.md`, de la spec v1.0 o del dictamen de Seguridad; no es negociable en esta fase.
- **[DECISIÓN DEL CO CERRADA]** — Decisión ya tomada por el CO y registrada en `DECISIONS.md`; no queda sujeta a validación de Nivel 2 ni a revisión posterior en esta spec.
- **[SUPUESTO]** — Se asume para dar coherencia a la spec; no confirmado por el CO; debe registrarse en `DECISIONS.md`.
- **[RECOMENDACIÓN]** — Juicio técnico del Spec Writer; requiere validación.
- **[PROPUESTA SUJETA A VALIDACIÓN]** — Juicio técnico que exige dictamen del CTO, del PM, de Seguridad o del CO antes de adoptarse. No se presenta como aprobado.
- **[PROPUESTA SUJETA A REVISIÓN CRIPTOGRÁFICA]** — Diseño que debe ser validado por Seguridad y el CTO; no se da por correcto.
- **[CANDIDATA A VERIFICAR EN FASE 2]** — Tecnología no probada en este entorno. Requiere venv, versión fijada, instalación, prueba mínima ejecutada y registro reales antes de declararla verificada.
- **[OBJETIVO DE MEDICIÓN — NO EXIGIBLE]** — Intención de medir sin umbral ni criterio de aceptación; **no** es un requisito exigible ni un CA encubierto.
- **[PARCIAL]** — Contenido representado pero no cerrado en esta fase.
- [NUEVO EN v1.1] — No existía en la spec v1.0.
- **[FIJACIÓN OBLIGATORIA DE SEGURIDAD]** — Corrección impuesta por `V11-SEC-DESIGN-DECISION.md` §2. Debe quedar escrita en el formato congelado de Fase 3. **Cambiar cualquiera de ellas en Fase 3 reabre el dictamen de Seguridad antes de escribir código.**

---

## 1. Nombre del proyecto

- [REQUISITO CONFIRMADO] **BLACKVAULT** — herramienta profesional de ciberseguridad para cifrar y descifrar archivos, de interfaz exclusivamente de línea de comandos (CLI), sin GUI, navegador ni aplicación web.
- [REQUISITO CONFIRMADO] [NUEVO EN v1.1] Nombre del incremento: **BLACKVAULT v1.1 — streaming autenticado y cifrado de carpetas**.
- [REQUISITO CONFIRMADO] Multiplataforma macOS / Linux / Windows mientras las dependencias lo permitan (BRIEF §1). `DECISIONS.md` §23 fija la primera entrega en macOS con núcleo portable.
- [DECISIÓN DEL CO CERRADA] El formato de contenedor de carpetas es **B1, un único `.bvault` con manifiesto cifrado** (`DECISIONS.md` punto 10). El sufijo `.bvault` es decisión de Nivel 2 del CTO; B1 ya no está sujeta a validación (BA-V11-01).

## 2. Resumen ejecutivo

- [REQUISITO CONFIRMADO] v1.0 resuelve el cifrado autenticado de archivos individuales con AES-256-GCM, gestión segura de claves, verificación de integridad y detección de claves incorrectas o archivos manipulados, con 22 secciones, 13 pruebas obligatorias y una puerta de gobernanza que prohíbe código sin aprobación del CO.
- [REQUISITO CONFIRMADO] [NUEVO EN v1.1] El CO amplió el alcance para cifrar un directorio de 708 archivos y 1.3 GB, y eligió explícitamente streaming autenticado y soporte de carpetas antes que dividir en partes o cifrar cada archivo por separado (`DECISIONS.md` §32).
- [REQUISITO CONFIRMADO — HALLAZGO VERIFICADO] El directorio existe, es plano, no contiene enlaces simbólicos y el mayor archivo mide ≈10,2 MiB; el volumen total, no el tamaño individual, es lo que obliga a streaming porque la salida es un contenedor único (B1).
- [DECISIÓN DEL CO CERRADA] La modalidad B1 (contenedor único `.bvault` con manifiesto cifrado) está **aprobada** por el CO (punto 10). B2 (árbol espejo de `.enc` + manifiesto separado) queda como **alternativa descartada con evidencia**: dejaría nombres y estructura en claro, no sería atómica y exigiría un artefacto de manifiesto suelto (§7.2). No hay criterio ni prueba alguna que dependa hoy de B2.
- [PROPUESTA SUJETA A REVISIÓN CRIPTOGRÁFICA] Se presenta una propuesta de cierre para cada uno de los 12 hallazgos F-01 a F-12: patrón publicado de nonce (32+64 bits), HKDF para el commit, presupuesto de invocaciones, cotas de DoS, validación temprana, semántica honesta del registro, rechazo de bits reservados, coherencia de umbral y AAD desde bytes leídos. Anexo A. **Ninguno se da por cerrado.**
- [REQUISITO CONFIRMADO] **El streaming continúa bloqueado.** Seguridad dictaminó APROBADO CON CONDICIONES y ordenó mantener `core/streaming.py` sin funcionalidad hasta cerrar F-01..F-12 y C-01..C-08. Esta spec no modifica ese estado.
- [RECOMENDACIÓN] Presentar la spec al BA, al CTO y al PM; la activación de implementación queda supeditada al dictamen de cierre de Seguridad y a la puerta F1-05.

## 3. Problema que resuelve

- [REQUISITO CONFIRMADO] v1.0 limita la operación a archivos individuales y rechaza directorios: la validación de rutas exige `is_file` y el umbral de operación única es de 64 MiB (`DECISIONS.md` §8 y §39; spec v1.0 §6.2 como SUPUESTO de exclusión).
- [REQUISITO CONFIRMADO — SUSTITUCIÓN EXPLÍCITA — BA-V11-10] **La exclusión de directorios completos registrada en spec v1.0 §6.2 y en `DECISIONS.md` §38 queda supernumerada y sin efecto** por `DECISIONS.md` §32 (punto 9) y punto 11. En v1.1 los directorios completos están **en alcance**. Un auditor no debe leer simultáneamente «directorios excluidos (pendiente)» y «directorios incluidos (confirmado)»: prevalece el punto 9 del CO.
- [REQUISITO CONFIRMADO — HALLAZGO VERIFICADO] El caso concreto del CO no puede cifrarse con v1.0: es un directorio de 708 archivos y 1.3 GB.
- [REQUISITO CONFIRMADO] El dictamen de Seguridad identificó cuatro decisiones criptográficas abiertas (nonce, suficiencia de aleatoriedad, separación de clave del commit, cotas de DoS) y ausencia total de evidencia de pruebas; por la regla de duda criptográfica, bloqueó streaming.
- [REQUISITO CONFIRMADO] Riesgos ya reconocidos que se agravan con el incremento: reordenamiento, duplicación e inserción de chunks; truncado del registro final; manipulación de cabecera; salida parcial; agotamiento de espacio por temporales; exposición de claves o nonces en logs.
- [NUEVO EN v1.1 — SUPUESTO] Riesgo adicional del modo carpeta: pérdida de nombres, rutas relativas o estructura durante la restauración, y modificación o desaparición de archivos de origen mientras se recorre el árbol.
- [RECOMENDACIÓN] No presentar el cifrado archivo por archivo como sustituto: el CO lo descartó y dejaría los nombres y la estructura en claro (§7.2).

## 4. Objetivo general

- [REQUISITO CONFIRMADO] Mantener la herramienta CLI profesional, segura, modular y auditada de v1.0 y ampliarla con un modo streaming autenticado y un modo de cifrado de carpetas que preserven confidencialidad, integridad, autenticidad y atomicidad de salida, sin escribir código mientras permanezcan abiertos los bloqueos de Seguridad y la puerta F1-05. El contenedor de salida es B1, ya decidida por el CO.

## 5. Objetivos específicos

- [REQUISITO CONFIRMADO] [NUEVO EN v1.1] Definir un formato de streaming autenticado que detecte truncado, reordenamiento, duplicación, inserción y bytes añadidos, con un registro de completitud de la secuencia verificado siempre.
- [REQUISITO CONFIRMADO] [NUEVO EN v1.1] Definir el cifrado recursivo de carpetas en contenedor único B1, conservando nombres, rutas relativas, estructura de subdirectorios y directorios vacíos.
- [FIJACIÓN OBLIGATORIA DE SEGURIDAD] [NUEVO EN v1.1] Reflejar el cierre formal del dictamen de Seguridad (F-01, F-02, F-06, F-08, F-09, F-10, F-11 y C-02 cerrados **en diseño**) y mantener **abiertos por evidencia** F-03, F-04, F-05, F-07, F-12 y C-01, C-03..C-08. Esta spec no da por cerrado ninguno por sí misma.
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1] Establecer criterios de aceptación verificables para 1.3 GB, 708 archivos, rechazos adversariales, ausencia de salida parcial, ausencia de secretos en logs, memoria acotada con métrica medible y compatibilidad controlada de versiones.
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1] Ampliar el plan de pruebas con los 13 casos originales y casos adversariales de streaming y carpeta, exigiendo evidencia por caso y disparadores deterministas.
- [REQUISITO CONFIRMADO] No declarar verificada ninguna biblioteca nueva; dejarlas como CANDIDATA A VERIFICAR EN FASE 2.

## 6. Alcance funcional

### 6.1 Incluido (REQUISITO CONFIRMADO / NUEVO EN v1.1)

- Todas las funcionalidades de v1.0: opciones 00-09, clave de 256 bits, `.enc`, verificación, consulta de información y gestión de claves.
- [REQUISITO CONFIRMADO] Streaming autenticado de un archivo grande, **diseñado pero no habilitado** hasta el cierre de Seguridad.
- [DECISIÓN DEL CO CERRADA] Cifrado recursivo de carpetas en **contenedor único `.bvault` con manifiesto cifrado (B1)**, aprobado por el CO (`DECISIONS.md` punto 10). No es una propuesta pendiente: los CA y las pruebas se escriben para B1 (BA-V11-01).
- [PROPUESTA SUJETA A VALIDACIÓN] Restauración de una carpeta a un directorio de destino con árbol y nombres intactos, usando un directorio de preparación y **promoción atómica solo si el destino no existe**; si existe, rechazo o confirmación explícita con ventana documentada (CTO-4).
- [PROPUESTA SUJETA A VALIDACIÓN] Regla explícita de enrutamiento por umbral y manejo de cambios en los archivos de origen durante la operación, con disparador determinista de prueba (BA-V11-05).
- [REQUISITO CONFIRMADO] **Compatibilidad de versiones (BA-V11-03, CTO-5):** v1.0 usa `version = 0x0001`; **ambos modos nuevos de v1.1** (streaming de archivo grande y contenedor de carpeta) usan `version = 0x0002`. Los `.enc` v1 (`0x0001`) se leen con un **analizador separado**, sin degradación, sin reinterpretarlos como v2 y **sin auto-conversión**. Cualquier otra versión se rechaza sin degradación (CA-14 de v1.0). Criterio y prueba dedicados en CA-V11-12 / P-36.
- [REQUISITO CONFIRMADO] [NUEVO EN v1.1] Configuración de prueba para CA-V11-01 con `MAX_FILE_SIZE ≥ 1.3 GB + margen` (p. ej. ≥ 2 GiB) y espacio libre ≈2× el volumen más margen, para que el criterio no falle por cota antes que por cifrado (BA-V11-07, F-05).

### 6.2 Excluido

- [REQUISITO CONFIRMADO] Interfaz gráfica, navegador, aplicación web, servicios externos y transmisión de claves.
- [REQUISITO CONFIRMADO] Algoritmos criptográficos propios; la construcción XOR de v1.0 se sustituye por un patrón publicado (**F-01 cerrado en diseño**, CTO-1). La forma `base XOR (0||i)` queda **prohibida** y la opción 64+64 **definitivamente retirada** (dictamen §2.1).
- [REQUISITO CONFIRMADO] Eliminación o modificación del original; sobrescritura sin autorización.
- [REQUISITO CONFIRMADO] Implementación de streaming, instalación de dependencias y ejecución de la batería en esta fase.
- [DECISIÓN DEL CO CERRADA — BA-V11-10] **Ya no está excluido el cifrado de directorios completos:** esa exclusión (spec v1.0 §6.2 / `DECISIONS.md` §38) queda supernumerada por `DECISIONS.md` punto 9 y punto 11. Tampoco está excluida la salida en contenedor único: es la opción B1 aprobada.
- [DECISIÓN DEL CO CERRADA — BA-V11-01] **B2 (árbol espejo de `.enc` + manifiesto separado) queda descartada**, no como opción viva: se conserva solo la evidencia de por qué el CO la rechazó (nombres y estructura en claro, promoción no atómica, manifiesto suelto). Ningún CA, prueba ni sección depende de B2.
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1] Se propone excluir: enlaces simbólicos, archivos de dispositivo, FIFO, sockets y otros tipos no regulares; el directorio evaluado tiene 0 enlaces simbólicos, por lo que la exclusión no reduce el caso de uso del CO. Sujeto a la decisión v1.1-5 (BA-V11-02).
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1] Se propone excluir la conservación de metadatos del sistema de archivos (permisos, propietario, fechas de modificación) en v1.1: se conservan rutas y contenido, no atributos. Sujeto a la decisión v1.1-3 (BA-V11-02).
- [SUPUESTO] Cifrado de varios directorios en una sola operación, nube, control de acceso por usuarios y recuperación sin clave continúan fuera de alcance.

## 7. Funcionalidades principales

### 7.1 Modalidad A — streaming autenticado de un archivo grande

- [REQUISITO CONFIRMADO] [NUEVO EN v1.1] Cifrar un único archivo que supere el umbral usando chunks autenticados: cabecera autenticada, nonce único por chunk, índice y longitud en el AAD, y registro final de completitud. La salida usa `version = 0x0002`.
- [REQUISITO CONFIRMADO] Descifrar y verificar recorriendo los chunks en orden, escribiendo cada fragmento verificado a un archivo temporal y promoviendo solo después de verificar el cierre.
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1] El modo en descifrado se decide exclusivamente por el campo `flags` autenticado, el `kind` y la coherencia de `header_len`; el umbral no se reevalúa al leer (F-11). El `.enc` v1 (`0x0001`) se enruta al analizador separado, nunca al de v2 (BA-V11-03, CTO-5).

### 7.2 Modalidad B — cifrado recursivo de carpetas (B1, decidida)

- [DECISIÓN DEL CO CERRADA] Tras la revisión BA (BA-V11-01) y `DECISIONS.md` punto 10, la modalidad de salida es **B1, contenedor único `.bvault` con manifiesto cifrado**. Ya no hay «dos opciones planteadas al CO»: la decisión v1.1-1 está cerrada. La comparación siguiente se conserva solo como registro de la decisión, no como alternativa abierta.

| Opción | Descripción | Estado tras la decisión del CO |
|---|---|---|
| **B1 — Contenedor único `.bvault` (APROBADA)** | Un único archivo de salida contiene cabecera, manifiesto autenticado, flujo de chunks con el contenido de todos los archivos y registro de cierre. | **Elegida.** Una sola salida, promoción atómica, nombres y estructura cifrados, un solo dominio de autenticación. El contenedor de 1.3 GB exige streaming. Todos los CA y pruebas (CA-V11-01/02/04, P-14, P-27..P-33) se escriben para B1, sin condicionalidad de formato. |
| **B2 — Árbol espejo de `.enc` con manifiesto autenticado** | Un `.enc` por archivo, más un manifiesto con rutas y hashes. | **Descartada por el CO** (`DECISIONS.md` punto 10). Evidencia del descarte: nombres y estructura en claro, promoción no atómica y manifiesto suelto que, si se pierde, deja archivos sin vínculo autenticado. No se conserva ningún CA ni prueba para B2. |

- [DECISIÓN DEL CO CERRADA] Justificación registrada: (i) el CO pidió proteger un directorio como unidad, no una colección; (ii) un único temporal en el mismo directorio permite renombrado atómico y evita árboles parcialmente restaurados; (iii) el manifiesto viaja cifrado y autenticado, por lo que nombres y rutas no se filtran; (iv) un solo `chunk_count` y un solo commit autentican la completitud de toda la carpeta; (v) B2 haría visible la estructura y añadiría un artefacto de manifiesto que debe gestionarse por separado.
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1] Estructura lógica del contenedor B1: cabecera de formato; registro de manifiesto (entradas de directorio y de archivo con ruta relativa canónica, tipo, tamaño y hash); registros de contenido de archivos encadenados en el mismo flujo de chunks; registro de cierre. **[FIJACIÓN OBLIGATORIA DE SEGURIDAD — dictamen §2.4]** El manifiesto viaja **dentro del flujo de chunks**, nunca en el bloque `metadata` de la cabecera (que permanece `metadata_len = 0`), para mantener una sola implementación de streaming para ambas modalidades (CTO §2.2).
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1] **Qué ocurre si se borran o renombran archivos durante la operación.** Se toma una instantánea al enumerar: para cada archivo se registran ruta relativa, tamaño, `mtime_ns` y, cuando esté disponible, `(device, inode)`. Antes de leer cada archivo se vuelve a consultar el estado; cualquier diferencia (desaparición, cambio de tamaño, cambio de `mtime`, cambio de identidad) provoca **abortado inmediato**: se descarta el temporal, no se promueve ninguna salida y se emite el mensaje uniforme de autenticidad según la tabla §14.1 (no un mensaje que revele la causa). Un renombrado se detecta como desaparición de la ruta esperada. Los archivos añadidos después de la enumeración **no** se incluyen: la semántica es «estado en el momento de la enumeración» y debe advertirse al operador (decisión v1.1-6). El hash de cada archivo calculado durante el cifrado se escribe en el manifiesto y se vuelve a verificar en la restauración.
- [PROPUESTA SUJETA A VALIDACIÓN — CTO-4] [NUEVO EN v1.1] **Promoción atómica del árbol.** La garantía fuerte solo es válida cuando el **destino no existe**: el renombrado del directorio de preparación a una ruta nueva es atómico en POSIX. Si el destino existe, `os.replace()` de directorio sobre un destino existente y no vacío falla. Por tanto: (i) por defecto se **rechaza** la operación con mensaje operativo; (ii) solo con **confirmación explícita** del operador se admite una secuencia de respaldo del destino antiguo + promoción, que es de **dos pasos y no atómica ante un crash**, con la ventana documentada en §14 y §16; (iii) se ejecuta `fsync` del directorio padre antes y después del renombrado; (iv) se exige una prueba de crash-consistency (P-38) que verifique que nunca queda un árbol parcial visible. Decisión operativa del PM; evidencia de QA (veánse RF-38, CA-V11-14).
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1] Rutas: relativas, separador `/`, UTF-8 normalizado, sin `.` ni `..`, sin prefijo de unidad ni raíz, sin barras iniciales. En restauración se re-validan contra el destino **incluso si el manifiesto está autenticado** (un atacante con la clave podría fabricar rutas `../`: RF-30). Se conservan mayúsculas y minúsculas. Longitud máxima de ruta y número máximo de entradas: cotas a fijar en Fase 3 (decisión v1.1-8, BA-V11-02).

### 7.3 Operaciones de menú afectadas

- [REQUISITO CONFIRMADO] [01] Encrypt File y [02] Decrypt File conservan su comportamiento v1.0 para archivos pequeños y delegan al streaming cuando proceda, una vez habilitado. La lectura de `.enc` v1 usa el analizador separado (BA-V11-03).
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1] Se proponen dos operaciones nuevas en el menú: **[10] Encrypt Folder** y **[11] Decrypt Folder**, con sus propios módulos y validaciones, sin alterar las opciones 00-09. Alternativamente, poder ampliar [01]/[02] con un conmutador de directorio; la elección es decisión de Nivel 2 (decisión v1.1-4).
- [PROPUESTA SUJETA A VALIDACIÓN] [06] Verify Encrypted File y [07] File Information deben reconocer `.bvault` e informar de versión, suite, modo, número de entradas y `chunk_count` sin entregar contenido ni crear salida; para `.enc` v1 informan con el analizador separado.

## 8. Requisitos funcionales

- [RF-01 a RF-23 — REQUISITO CONFIRMADO] Permanecen vigentes sin cambio, con la salvedad de RF-23: el procesamiento por bloques sigue bloqueado.

Nuevos requisitos del incremento:

- [RF-24 — NUEVO EN v1.1 — PROPUESTA SUJETA A REVISIÓN CRIPTOGRÁFICA] El sistema debe cifrar en streaming con cabecera autenticada como AAD, un nonce único por chunk, `AAD_i` que incluya la cabecera completa leída, el índice `i` y `clen_i`, y un registro de cierre verificado siempre.
- [RF-25 — NUEVO EN v1.1 — PROPUESTA SUJETA A VALIDACIÓN] El sistema debe enrutar a modo de operación única o a streaming por el tamaño del plaintext medido antes de cifrar; en descifrado debe usar solo `flags` autenticado, `kind` y la coherencia de `header_len`, nunca reevaluar el umbral (cierre F-11).
- [RF-26 — NUEVO EN v1.1 — DECISIÓN DEL CO CERRADA] El sistema debe cifrar carpetas en un **contenedor único `.bvault` con manifiesto cifrado (B1)**. Se elimina la cláusula «sujeto a la decisión v1.1-1»: la decisión está cerrada por `DECISIONS.md` punto 10 (BA-V11-01).
- [RF-27 — NUEVO EN v1.1 — PROPUESTA SUJETA A VALIDACIÓN] El manifiesto debe incluir de forma canónica tipo de entrada, ruta relativa, tamaño y hash de contenido, viajar como registros del flujo de chunks y quedar cubierto por el AAD del flujo.
- [RF-28 — NUEVO EN v1.1 — PROPUESTA SUJETA A VALIDACIÓN] El sistema debe detectar borrado, renombrado o modificación de archivos de origen durante la operación y abortar sin salida, conforme a §7.2, con un disparador determinista de prueba según P-30 (BA-V11-05).
- [RF-29 — NUEVO EN v1.1 — PROPUESTA SUJETA A VALIDACIÓN] La restauración debe escribir en un directorio de preparación y promoverlo solo después de verificar todos los chunks y el cierre; cualquier fallo debe eliminar la preparación. La promoción atómica exige destino inexistente (CTO-4, RF-38).
- [RF-30 — NUEVO EN v1.1 — PROPUESTA SUJETA A VALIDACIÓN] El sistema debe rechazar enlaces simbólicos, rutas que escapen del destino y tipos de archivo no regulares, sin seguirlos ni crearlos, incluso cuando el manifiesto esté autenticado.
- [RF-31 — NUEVO EN v1.1 — FIJACIÓN OBLIGATORIA DE SEGURIDAD — dictamen §2.1] La derivación de nonce debe usar el patrón publicado de **prefijo aleatorio `R` de 32 bits + contador de 64 bits = 96 bits = 12 bytes** conforme a NIST SP 800-38D §8.2.1, coherente con `nonce_len = 12`. **CORRECCIÓN MATERIAL: el contador de 64 bits es GLOBAL y MONÓTONO POR CLAVE, NUNCA se reinicia por operación.** El prefijo `R` de 32 bits es solo **defensa en profundidad**, no la fuente principal de unicidad. Con `R` por operación y contador reiniciado, dos chunks de operaciones distintas colisionarían si `R_A = R_B` y el índice coincide (probabilidad `2^-32` por par): la cota sería **`q²/2^33`** (≈0,25 colisiones esperadas con `q = 2^16`), **inaceptable** para un contenedor de 708 archivos con clave compartida; la cota `q²/2^97` del esquema XOR no es aplicable. Quedan **definitivamente retiradas** la alternativa 64+64 (IV de 16 bytes, incompatible con `nonce_len = 12`) y la forma `base XOR (0||i)` (**prohibida**). F-01 y CTO-1 cerrados en diseño; la mecánica de contador global queda bajo F-04/C-01, **abierta**.
- [RF-32 — NUEVO EN v1.1 — FIJACIÓN OBLIGATORIA DE SEGURIDAD — dictamen §2.3] La clave del registro de cierre se deriva como **`K_commit = HKDF-Expand(PRK, "BLACKVAULT/COMMIT/v1" || key_id || H_stream, 32)`**, donde **PRK es la clave maestra, nunca `key_id`**; `key_id` aparece solo como **contexto público** dentro de `info`, jamás como material de clave. `K_commit` se usa **exclusivamente** para `commit_tag`, con **`M_commit = "BVCMIT01" || H_stream || uint64_be(chunk_count) || tag_N-1`**. Semántica honesta: **prueba de completitud de la secuencia de chunks**, **no key commitment** (AES-256-GCM no es un AEAD comprometido). F-02, F-08 y C-02 cerrados en diseño; disponibilidad de HKDF-Expand en C-05 y su uso en C-06.
- [RF-33 — NUEVO EN v1.1 — PROPUESTA SUJETA A VALIDACIÓN] El sistema debe rechazar cualquier valor de `flags` con bits reservados activos y cualquier versión o suite no soportada, sin degradación. El resultado observable sigue la tabla de clasificación §14.1: es un mensaje **operativo**, no el uniforme de autenticidad (BA-V11-06).
- [RF-34 — NUEVO EN v1.1 — FIJACIÓN OBLIGATORIA DE SEGURIDAD — dictamen §2.4/CTO-2] El sistema debe validar todas las cotas antes de cualquier bucle o asignación de memoria, tanto en cifrado como en descifrado. `header_len` **no es el literal 69 (prohibido)**: se deriva de la **única** función de serialización canónica de `integrity/format.py`, resultando **78 bytes fijos** = `8+2+1+1+1+16+1+12+4+8+4+8+8+4`. F-06 cerrado en diseño; la comprobación aritmética se revisa en Fase 3 con revisión criptográfica, sin cambiar el valor.
- [RF-35 — NUEVO EN v1.1 — PROPUESTA SUJETA A VALIDACIÓN] La verificación de etiqueta debe ejecutarse también cuando el cuerpo está vacío; no debe existir retorno anticipado por longitud cero.
- [RF-36 — NUEVO EN v1.1 — REQUISITO CONFIRMADO] El mensaje de fallo debe ser **uniforme e indistinguible** entre clave incorrecta, manipulación, índice incorrecto, commit inválido, truncado y cambio concurrente de fuentes, y no debe incluir claves, nonces ni etiquetas. Esto aplica a la **clase de autenticidad** de la tabla §14.1; los errores de formato/cota usan el mensaje operativo separado de esa misma tabla, sin revelar causa criptográfica (BA-V11-06).
- [RF-37 — NUEVO EN v1.1 — REQUISITO CONFIRMADO — BA-V11-03/CTO-5] El sistema debe escribir `version = 0x0002` en ambos modos nuevos y leer `.enc` v1 (`0x0001`) mediante un analizador separado, sin degradación ni auto-conversión. Toda otra versión se rechaza con mensaje operativo.
- [RF-38 — NUEVO EN v1.1 — PROPUESTA SUJETA A VALIDACIÓN — CTO-4] La promoción de un árbol restaurado debe ser atómica solo con destino inexistente; si el destino existe, debe rechazarse salvo confirmación explícita con ventana documentada, con `fsync` de directorio y prueba de crash-consistency.

## 9. Requisitos no funcionales

- [RNF-01 a RNF-13 — REQUISITO CONFIRMADO] Permanecen vigentes.
- [RNF-14 — NUEVO EN v1.1 — PROPUESTA SUJETA A VALIDACIÓN — BA-V11-04] Sustituye la afirmación asintótica `O(chunk_size)` por una **métrica medible**: el **pico de RSS del proceso** debe satisfacer `RSS_pico ≤ 4 × chunk_size + 64 MiB` (sobrecarga constante del intérprete, buffers y manifiesto) durante cifrado y descifrado de 1.3 GB, y `RSS_pico_manifiesto ≤ 64 MiB` al procesar el manifiesto de 708 entradas, sin crecimiento al duplicar las entradas a 1416 en una fixture de escalado. Herramienta: `/usr/bin/time -l` en macOS (`maximum resident set size`) y `/usr/bin/time -v` en Linux, con muestreo complementario de `ps` si se requiere; se registran comando, umbral y **valor observado real**. El criterio falla si el valor observado excede el umbral. Los umbrales numéricos son propuesta a validar en Fase 3 con medición real; **no se afirma valor observado alguno en esta spec**. Criterios: CA-V11-07 y CA-V11-13.
- [RNF-15 — NUEVO EN v1.1 — PROPUESTA SUJETA A VALIDACIÓN — BA-V11-07] Debe comprobarse el espacio libre disponible, con margen, antes de crear cualquier temporal; se requiere cabida para ≈2× el volumen del caso (origen + temporal + salida) más margen. `MAX_FILE_SIZE` debe ser configurable; para la prueba de CA-V11-01 se fija explícitamente **≥ 1.3 GB + margen** (p. ej. ≥ 2 GiB), con independencia del valor conservador por defecto que quede registrado en la decisión v1.1-8.
- [RNF-16 — NUEVO EN v1.1 — PROPUESTA SUJETA A VALIDACIÓN] Ningún error, interrupción o rechazo por cota debe dejar temporales huérfanos ni salidas parciales; incluye los fallos de promoción de árbol y los crash simulados (CTO-4).
- [RNF-17 — NUEVO EN v1.1 — REQUISITO CONFIRMADO] Ningún log, reporte, mensaje ni configuración debe contener clave, contraseña, nonce crudo, etiqueta ni la causa criptográfica exacta del fallo. La detección se hace con valores sembrados conocidos (CA-V11-05): véase §19.4. La clasificación de mensajes de §14.1 acota qué errores pueden ser específicos (formato/cota/estado) y cuáles deben ser uniformes (autenticidad), sin que ninguno filtre secretos (BA-V11-06).
- [RNF-18 — NUEVO EN v1.1 — PROPUESTA SUJETA A VALIDACIÓN] El indicador de progreso debe informar de chunks o entradas procesadas sin revelar rutas absolutas completas en entornos compartidos.
- [RNF-19 — OBJETIVO DE MEDICIÓN — NO EXIGIBLE — BA-V11-09] **Se retira como requisito exigible.** La duración con 1.3 GB se registrará como dato de medición (CA-V11-06) con fines informativos, **sin umbral, sin criterio de aceptación y sin asociación en la matriz §19.5**. No debe interpretarse como «sesión razonable» verificable ni como CA encubierto. El tamaño de chunk y el umbral definitivos se revisan solo con medición real (RNF-12).

## 10. Arquitectura técnica propuesta

[PROPUESTA SUJETA A VALIDACIÓN DEL CTO Y DEL PM — no aprobada; sin código.]

### 10.1 Capas y contratos

- [REQUISITO CONFIRMADO] Se conserva la separación de v1.0: CLI, servicios, núcleo, claves, archivos, integridad, configuración, errores y logging. La CLI nunca importa criptografía ni `core/`.
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1] `core/streaming.py` pasa de espacio reservado a coordinador del flujo por chunks **solo tras** el cierre de F-01..F-12 y C-01..C-08 y la puerta F1-05. Su barrera `require_approval()` permanece intacta; invoca la fachada criptográfica y `integrity/`, pero no realiza E/S ni decide rutas.
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1] `files/walk.py` (nuevo): enumeración recursiva, canonicalización de rutas relativas, detección de tipos no regulares y captura de la instantánea de metadatos. No implementa criptografía.
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1] `integrity/manifest.py` (nuevo): serialización canónica y validación del manifiesto de carpetas; construye el AAD desde bytes leídos, jamás desde campos interpretados.
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1 — CTO-4] `files/tree_write.py` (nuevo, propuesto por el CTO): `AtomicTreeWriter`, separado de `AtomicWriter` para no convertir este último en un escritor polimórfico y evitar regresiones en v1.0; reutiliza sus garantías (mismo directorio, permisos desde creación, `fsync`, limpieza) y añade `fsync` de directorio y la semántica de destino inexistente. Decisión Nivel 2 del PM con revisión del CTO.
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1] `integrity/format.py` posee la **única** función de serialización canónica; de ella se deriva `header_len` (CTO-2), sin literales duplicados.
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1 — CTO, §3] Se conserva la fachada ya existente `core/aead.py` + `core/nonce.py` + `core/kdf.py`; **no se introduce `crypto.py`**. El contrato lógico `sell`/`open`/`random_bytes`/`derive_commit_key` se implementa como funciones de esos tres módulos. Decisión Nivel 2 a registrar en `DECISIONS.md`.
- [REQUISITO CONFIRMADO] `core/aead.py` (o la fachada que se decida) es el único contacto con la biblioteca AES-GCM; la etiqueta de 16 bytes la gestiona la librería. Ninguna biblioteca está verificada.

### 10.2 Estructura de directorios (incremento)

- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1] Sin crear archivos ahora, el árbol real ya contiene `core/aead.py`, `core/nonce.py`, `core/kdf.py`, `core/streaming.py` (barrera), `files/io_stream.py`, `files/paths.py`, `files/safe_write.py`, `integrity/format.py` e `integrity/verifier.py`; por tanto el incremento **no crea una fachada cripto nueva**, solo activa, extiende y añade: `files/walk.py`, `files/tree_write.py`, `integrity/manifest.py`, `services/folder_service.py`, `cli/commands/encrypt_folder.py` y `cli/commands/decrypt_folder.py`, y activa `core/streaming.py` solo tras las puertas. Decisión Nivel 2 del CTO/PM.
- [REQUISITO CONFIRMADO] `docs/spec/` permanece como fuente autoritativa de requisitos; `DECISIONS.md` registra toda decisión de Nivel 1 y Nivel 2.

### 10.3 Formato de streaming (base de ambas modalidades)

- [FIJACIÓN OBLIGATORIA DE SEGURIDAD — dictamen §2.1] Saltos de formato frente a v1.0: **`version = 0x0002` para ambos modos nuevos** (BA-V11-03, CTO-5); campo `kind` explícito (`0x01` archivo, `0x02` carpeta) para no sobrecargar `flags`; `flags` con máscara estricta; **nonce = `R` aleatorio de 32 bits + contador GLOBAL y MONÓTONO POR CLAVE de 64 bits (96 bits = 12 bytes)** según NIST SP 800-38D §8.2.1 (CTO-1 y F-01 cerrados en diseño). El contador **nunca se reinicia por operación**; `R` es solo defensa en profundidad. Con `R` por operación la cota sería `q²/2^33`, inaceptable. La alternativa 64+64 queda **definitivamente retirada** y la forma `base XOR (0||i)` **prohibida**. F-04/C-01 siguen abiertos por la mecánica de reserva/rotación.
- [FIJACIÓN OBLIGATORIA DE SEGURIDAD — dictamen §2.3] `AAD_i = "BVCHNK01" || H_stream || uint64_be(i) || uint32_be(clen_i)`, con `H_stream` copia byte a byte de la cabecera leída (F-10). Registro de cierre con prefijo de dominio `BVCMIT01`, **`M_commit = "BVCMIT01" || H_stream || uint64_be(chunk_count) || tag_N-1`** y **`K_commit = HKDF-Expand(PRK, "BLACKVAULT/COMMIT/v1" || key_id || H_stream, 32)`**, con **PRK = clave maestra, nunca `key_id`** (contexto público dentro de `info`), uso exclusivo de `K_commit` para `commit_tag`; semántica de **completitud de secuencia, no key commitment** (F-02/F-08/C-02 cerrados en diseño).
- [FIJACIÓN OBLIGATORIA DE SEGURIDAD — dictamen §2.4/CTO-2] `header_len` se **deriva de la única serialización canónica** de `integrity/format.py`, **nunca del literal 69 (prohibido)**: son **78 bytes fijos** = `8+2+1+1+1+16+1+12+4+8+4+8+8+4`. El manifiesto viaja **dentro del flujo de chunks**, nunca en `metadata` (**`metadata_len = 0`**). Se valida antes de cualquier bucle o asignación (F-06 cerrado en diseño, RF-34). Congelado en Fase 3 con revisión criptográfica; cambiarlo reabre el dictamen.
- [DECISIÓN v1.1-8 REGISTRADA + FIJACIÓN OBLIGATORIA DE SEGURIDAD — dictamen §2.2] Cotas ya registradas en `DECISIONS.md` y validadas tempranamente (F-06 cerrado en diseño; F-05/C-03 abiertos): **`chunk_size = 1 MiB` por defecto**, **`MAX_CHUNK_SIZE = 64 MiB`**, **`MAX_ENTRIES = 100000`**, **longitud máxima de ruta = 4096 bytes**, **`MAX_FILE_SIZE` configurable con valor de prueba ≥ 1.3 GB + margen** (BA-V11-07) y espacio libre ≈2× el volumen más margen antes de crear temporales. `MAX_CHUNK_COUNT` y los valores definitivos quedan sujetos a validación con datos reales (C-03); ningún valor se da por verificado.
- **[FIJACIÓN OBLIGATORIA DE SEGURIDAD — dictamen §2.2] Presupuesto GCM y reserva de contadores:** el presupuesto efectivo es **2^32 invocaciones AES-GCM por clave** = `min(2^64, 2^32)` (aunque el campo contador tenga 64 bits). La rotación debe dispararse **antes** de alcanzarlo, **con margen**. La invocación del registro de cierre **se contabiliza** en el presupuesto de la clave que use; si se emplea `K_commit` derivada, **esa clave se contabiliza por separado** y la separación queda documentada. La reserva del rango de contadores es **atómica y crash-safe**: se reserva antes del primer chunk y se persiste con `fsync`; si el proceso muere tras reservar, **el rango se consume y nunca se reutiliza** (dirección segura del fallo); dos reservadores concurrentes **deben serializarse o fallar rápido**, nunca asignar el mismo rango. El número de archivos por clave también se acota. Mecánica bajo F-04/C-01, **abierta**; a probar en C-04.
- [REQUISITO CONFIRMADO] Compatibilidad: `.enc` v1 (`0x0001`) se enruta a un analizador separado, sin degradación ni auto-conversión; versión desconocida se rechaza con mensaje operativo (BA-V11-03, CTO-5).

## 11. Tecnologías recomendadas y justificación

[PROPUESTA SUJETA A VALIDACIÓN — entregable 4 de v1.0, todavía PARCIAL.]

- [REQUISITO CONFIRMADO] Ninguna biblioteca está verificada. Ninguna se ha instalado en esta tarea.
- [CANDIDATA A VERIFICAR EN FASE 2] `cryptography` / `AESGCM`: criterio de verificación — venv, versión fijada, instalación, prueba mínima de ida y vuelta AES-256-GCM y de fallo de autenticación, registro de versión real, comando, salida y SO. Un `import` existente en `core/aead.py` **no constituye verificación**.
- [CANDIDATA A VERIFICAR EN FASE 2] `PyNaCl`: el mismo criterio, comprobando explícitamente si expone AES-256-GCM.
- [CANDIDATA A VERIFICAR EN FASE 2] [NUEVO EN v1.1] Implementación de HKDF-Expand para F-02: criterio — confirmar la API real en la versión fijada y ejecutar una prueba mínima de derivación con dominio separado, registrando versión y salida. No se afirma disponibilidad.
- [CANDIDATA A VERIFICAR EN FASE 2] [NUEVO EN v1.1] Marcos de pruebas para datos de 1.3 GB, fixtures de 708 archivos, fixtures de escalado de manifiesto, sembrado de nonces conocidos y hooks deterministas (BA-V11-04/05): criterio — fijar versión, instalar en venv, ejecutar prueba mínima y registrar versión y salida.
- [CANDIDATA A VERIFICAR EN FASE 2] Utilidades de medición de memoria (`/usr/bin/time -l` / `-v`, `ps`) y de bloqueo de archivos por SO: criterio — ejecutar una medición mínima y registrar comando y salida real en cada SO objetivo.
- [REQUISITO CONFIRMADO] Criterio común: sin venv + versión fijada + prueba mínima ejecutada + registro real, la tecnología permanece como **CANDIDATA A VERIFICAR EN FASE 2**.
- [RECOMENDACIÓN] No instalar dependencias globales (BRIEF §11).

## 12. Modelo de datos preliminar

[PROPUESTA SUJETA A VALIDACIÓN / REVISIÓN CRIPTOGRÁFICA — no implementado.]

- [REQUISITO CONFIRMADO] El formato v1.0 de operación única (`0x0001`) se mantiene **para lectura** mediante analizador separado (BA-V11-03, CTO-5). No se auto-convierte.
- [FIJACIÓN OBLIGATORIA DE SEGURIDAD — dictamen §2.1/§2.4] [NUEVO EN v1.1] Cabecera streaming de v1.1 (`0x0002`, ambos modos nuevos): `magic` (8), `version` (2), `suite` (1), `kind` (1), `flags` (1), `key_id` (16), `nonce_len` (1), `nonce_prefix` (12, = **`R` aleatorio de 32 bits + contador GLOBAL MONÓTONO por clave de 64 bits**), `header_len` (4, **derivado de la única serialización canónica: 78 bytes fijos** = `8+2+1+1+1+16+1+12+4+8+4+8+8+4`; **prohibido el literal 69**), `plaintext_len` (8), `chunk_size` (4), `chunk_count` (8), `entry_count` (8), `metadata_len` (4, **`0` en v1.1 — fijación: el manifiesto viaja en el flujo de chunks**), `metadata` (0). Big-endian. Longitudes y orden exactos se **congelan en Fase 3** con revisión criptográfica; cambiar cualquiera de estas fijaciones reabre el dictamen antes de escribir código.
- [PROPUESTA SUJETA A REVISIÓN CRIPTOGRÁFICA] [NUEVO EN v1.1] Registro por chunk: `uint64_be(i) || uint32_be(clen_i) || ciphertext_i || tag_i(16)`. Extensión del AAD según §10.3.
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1] Entrada de manifiesto de carpeta: `entry_type` (directorio/archivo), `path_len`, `path` UTF-8 canónico, `content_len` (archivos), `content_sha256` (archivos). Viaja como registros en el flujo de chunks, no en `metadata`. Los directorios vacíos se representan explícitamente.
- [FIJACIÓN OBLIGATORIA DE SEGURIDAD — dictamen §2.3] [NUEVO EN v1.1] Registro de cierre: `M_commit = "BVCMIT01" || H_stream || uint64_be(chunk_count) || tag_N-1`, con `commit_tag` calculado con **`K_commit = HKDF-Expand(PRK, "BLACKVAULT/COMMIT/v1" || key_id || H_stream, 32)`**, **PRK = clave maestra, nunca `key_id`** (contexto público), uso exclusivo para `commit_tag`. Se verifica también con `N = 1` (F-07 abierta por evidencia). Semántica: **completitud de secuencia, no key commitment** (F-08 cerrado).
- [REQUISITO CONFIRMADO] La clave nunca viaja dentro del archivo cifrado; solo su identificador.

## 13. APIs e integraciones

- [REQUISITO CONFIRMADO] No se requieren APIs externas ni envío de claves o secretos a terceros.
- [REQUISITO CONFIRMADO] Integración con el generador seguro del SO para claves, prefijos de nonce y nombres temporales.
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1] Contrato interno `core/streaming.py` → `core/aead.py` / `core/nonce.py` / `core/kdf.py`: `sell(nonce, plaintext, aad)`, `open(nonce, ciphertext, tag, aad)`, `random_bytes(n)` y, si procede, `derive_commit_key(context)`.
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1] Contrato con `files/walk.py`: entrega entradas validadas y bloques de `chunk_size`; `core/` no decide rutas ni realiza E/S directa. El hook determinista de prueba (P-30) se inyecta en `services/folder_service.py`, nunca en `core/`.
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1] Contrato con `integrity/verifier.py`: devuelve solo resultado de verificación, nunca contenido a la CLI; la operación 06 usa el mismo analizador que el descifrado y descarta la salida. Debe existir un **analizador separado para v1** (`0x0001`) y otro para v2 (`0x0002`), sin ruta de conversión entre ellos (BA-V11-03, CTO-5).
- [RECOMENDACIÓN] Definir una interfaz estable CLI↔núcleo para probar sin terminal.

## 14. Consideraciones de UX/UI

- [REQUISITO CONFIRMADO] Se conservan banner ASCII, colores, menú numerado, indicadores de progreso y mensajes diferenciados de v1.0.
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1] Advertencia previa específica para carpetas: número de archivos, tamaño total estimado, destino de salida y política de instantánea (los archivos añadidos después de la enumeración no se incluyen; decisión v1.1-6).
- [PROPUESTA SUJETA A VALIDACIÓN] [NUEVO EN v1.1] Advertencia si se detectan enlaces simbólicos o tipos no regulares: se rechazan, sin seguirlos (decisión v1.1-5).
- [PROPUESTA SUJETA A VALIDACIÓN — CTO-4] [NUEVO EN v1.1] Si el destino de restauración ya existe: por defecto **rechazo** con mensaje operativo. Solo tras confirmación explícita se admite la ruta de respaldo + promoción, que se anuncia como **no atómica** y con la ventana temporal documentada (desde que se mueve el destino antiguo hasta que se completa la promoción). Debe informarse del `fsync` de directorio realizado.
- [REQUISITO CONFIRMADO] Mensaje de error genérico y uniforme para clave incorrecta, manipulación, truncado, índice y commit; sin causa criptográfica explotable (RNF-17, RF-36).

### 14.1 Tabla de clasificación de mensajes (BA-V11-06)

| Clase | Casos incluidos | Mensaje observable | Criterios / pruebas |
|---|---|---|---|
| **Formato / cota no soportada** | Versión no soportada (incluida versión desconocida), suite no soportado, `flags` con bits reservados, `kind` inválido, `header_len` incoherente con la serialización canónica, `chunk_size = 0`, `chunk_count` incoherente, `plaintext_len` o `entry_count` sobre cota | **Operativo y claro**: «formato o cota no soportada» + código identificador de la clase. Distinto del mensaje de autenticidad; **sin** causa criptográfica ni secretos | CA-V11-08, CA-V11-12, CA-V11-15, P-23, P-24, P-36 |
| **Autenticidad / integridad** | Clave incorrecta, etiqueta inválida, truncado de chunk o commit, reordenamiento, duplicación, inserción de chunk de otro archivo, bytes añadidos tras el commit, `commit_tag` inválido, manifiesto o hash de entrada manipulado, cambio concurrente de fuentes | **Uniforme y genérico**: «clave incorrecta o archivo manipulado», indistinguible entre todas estas causas; sin nonces, etiquetas ni claves | CA-V11-03, CA-V11-09, CA-V11-05, CA-V11-15, P-15..P-22, P-30, P-32 |
| **Estado del producto / operación** | Streaming no aprobado (barrera `require_approval()`), destino existente sin confirmación, espacio libre insuficiente, enlaces simbólicos o tipos no regulares, interrupción | **Operativo, específico y documentado**; no debe ser confundible con los mensajes de autenticidad. El mensaje de «streaming no aprobado» queda a revisión de Seguridad en C-08, **sin cerrar** | CA-V11-11, CA-V11-14, P-31, P-34, P-37, P-38 |

La tabla es la referencia única: RF-36 y RNF-17 rigen la clase de autenticidad; CA-V11-08 y P-23/P-24 rigen la clase de formato/cota. Ninguna clase filtra secretos. La confirmación documentada de indistinguibilidad dentro de la clase de autenticidad sigue compitiendo a Seguridad (C-08), abierta.

- [SUPUESTO] Terminal con ANSI; degradación a texto plano sin pérdida de información.

## 15. Requisitos de seguridad

### 15.1 Modelo de amenazas (ampliación)

- [REQUISITO CONFIRMADO] Se mantienen las amenazas de v1.0 y las nueve filas del análisis STRIDE del dictamen (`SEC-FORMAT-REVIEW.md` §2).
- [NUEVO EN v1.1 — PROPUESTA SUJETA A VALIDACIÓN] Amenazas adicionales de carpeta: fuga de nombres y estructura; árbol parcialmente restaurado; borrado, renombrado o modificación concurrente de fuentes; rutas que escapen del destino; enlaces simbólicos que redirijan la escritura; manifiesto no vinculado al contenido; destino existente que rompa la atomicidad (CTO-4).
- [FIJACIÓN OBLIGATORIA DE SEGURIDAD — dictamen §2] Controles: contenedor único cifrado (B1) con manifiesto autenticado **en el flujo de chunks**; preparación y promoción atómica con destino inexistente; instantánea con re-stat y hash; rechazo de enlaces y rutas no canónicas; **nonce 32+64 con contador global monótono por clave y presupuesto de 2^32 invocaciones con reserva atómica crash-safe**; **HKDF desde la clave maestra para el commit**; **`header_len = 78` derivado**; cotas tempranas; semántica honesta del registro; AAD desde bytes leídos; analizador separado para v1. La clasificación de mensajes de §14.1 acota la información observable.

### 15.2 Estado del bloqueo criptográfico

- [REQUISITO CONFIRMADO] Veredicto del dictamen vigente `V11-SEC-DESIGN-DECISION.md`: **IMPLEMENTACIÓN DE STREAMING APROBADA CON CONDICIONES**; la duda de *diseño* se disipa, la duda de *evidencia* permanece; decisión operativa: **`core/streaming.py` continúa sin funcionalidad** mientras subsista cualquiera de las condiciones de §6. CA-07 y la prueba 9 siguen en SKIP.
- [REQUISITO CONFIRMADO] Cierre formal del dictamen: **cerrados en diseño F-01, F-02, F-06, F-08, F-09, F-10, F-11 y C-02**; **abiertos por evidencia/registro/aprobación F-03, F-04, F-05, F-07, F-12 y C-01, C-03, C-04, C-05, C-06, C-07, C-08**. «Cerrado en diseño» significa que la regla correcta está escrita y es criptográficamente aceptable; no que esté implementada o probada. Esta spec no cierra nada por sí misma.
- [REQUISITO CONFIRMADO] La condición C1/C-05 (biblioteca verificada) tampoco está cerrada: todas las candidatas son **CANDIDATA A VERIFICAR EN FASE 2**; la disponibilidad de HKDF-Expand se comprueba en C-05 y su uso en C-06.
- [FIJACIÓN OBLIGATORIA DE SEGURIDAD] Las fijaciones del dictamen §2 y su riesgo de reapertura se consolidan en la **§15.4**; la propuesta de cierre de F-01 a F-12 figura en el Anexo A y la ruta de C-01 a C-08 en el Anexo B. **Ninguna propuesta constituye cierre efectivo** hasta el dictamen documentado de Seguridad.

### 15.3 Controles confirmados

- [REQUISITO CONFIRMADO] AES-256-GCM, RNG del SO, sin algoritmos propios, clave nunca dentro del archivo, validación antes de entregar salida, sin secretos en logs, rechazo de versiones no soportadas, analizador separado para `.enc` v1 sin degradación.
- [REQUISITO CONFIRMADO] Regla de duda criptográfica: ante duda documentada, bloquear streaming. La duda de diseño ya no existe (dictamen §1.1); subsiste la de evidencia.

### 15.4 Fijaciones obligatorias del dictamen de Seguridad (formato congelado de Fase 3)

[FIJACIÓN OBLIGATORIA DE SEGURIDAD — `V11-SEC-DESIGN-DECISION.md` §2 y §3. Todas deben quedar escritas en el formato congelado de Fase 3.]

| # | Fijación | Contenido exacto | Sección donde quedó |
|---|---|---|---|
| SF-1 | **Nonce con contador global** | 32 bits aleatorios `R` + 64 bits de contador = 96 bits = 12 bytes. El contador es **global y monótono por clave, nunca reiniciado por operación**; `R` es defensa en profundidad. Con `R` por operación la cota sería `q²/2^33`, inaceptable. Retiradas 64+64 y `base XOR (0||i)`. | §8 RF-31, §10.3, §12, §15.1, §16, Anexo A F-01 |
| SF-2 | **Presupuesto GCM y reserva** | **2^32 invocaciones por clave** = `min(2^64, 2^32)`; rotación anticipada con margen; invocación del commit contabilizada y `K_commit` contabilizada aparte; reserva **atómica y crash-safe** con `fsync`; si el proceso muere tras reservar, el rango se consume y nunca se reutiliza; reservadores concurrentes se serializan o fallan rápido; archivos por clave acotados. | §10.3, §12, §15.1, §16, Anexo A F-04 |
| SF-3 | **Fórmula del commit** | PRK = clave maestra (nunca `key_id`); `K_commit = HKDF-Expand(PRK, "BLACKVAULT/COMMIT/v1" || key_id || H_stream, 32)`; `key_id` solo contexto público; uso exclusivo para `commit_tag`; `M_commit = "BVCMIT01" || H_stream || uint64_be(chunk_count) || tag_N-1`; completitud de secuencia, **no key commitment**. | §8 RF-32, §10.3, §12, §15.1, Anexo A F-02/F-08 |
| SF-4 | **`header_len` derivado** | **78 bytes** = `8+2+1+1+1+16+1+12+4+8+4+8+8+4`, derivado de la única serialización canónica. **Prohibido el literal 69.** | §8 RF-34, §10.1, §10.3, §12, §14.1, Anexo A F-06 |
| SF-5 | **Manifiesto en el flujo** | El manifiesto viaja **dentro del flujo de chunks**, nunca en `metadata`; **`metadata_len = 0`**. | §7.2, §10.3, §12, §15.1 |
| SF-6 | **Reapertura del dictamen** | Si Fase 3 cambia SF-1, SF-2, SF-3, SF-4 o SF-5, se **reabre el dictamen de Seguridad antes de escribir código**. | §15.4, §20 (Fase 3), §22 punto 13, ANEXO D D.3 |

**No cierre por evidencia:** SF-1 y SF-2 permanecen bajo F-04/C-01 (abiertos); SF-3 bajo C-05/C-06 (abiertas); SF-4 quedó cerrado en diseño como F-06 pero sus valores numéricos siguen en C-03; SF-5 queda por verificar en C-04. **Ninguna de estas fijaciones autoriza implementación.** 

## 16. Riesgos técnicos y operativos

[PROPUESTA SUJETA A VALIDACIÓN DEL PM Y DEL CTO — identificación inicial, no evaluación aprobada.]

| Riesgo | Impacto | Mitigación propuesta | Estado |
|---|---|---|---|
| Construcción de nonce propia / agotamiento GCM | Alto — reutilización de `(clave, nonce)` | Patrón NIST §8.2.1: `R` 32 bits + **contador global monótono por clave** de 64 bits; `R` solo defensa en profundidad (con `R` por operación, `q²/2^33` inaceptable); presupuesto **2^32**, rotación anticipada con margen, reserva atómica crash-safe con `fsync`, quema de rangos y concurrencia serializada o fail-fast (F-01 cerrado en diseño) | **Abierto, bloqueante, F-04/C-01** |
| Commit sin separación de dominio | Alto — usos de clave mezclados | `K_commit = HKDF-Expand(PRK, "BLACKVAULT/COMMIT/v1" || key_id || H_stream, 32)`, PRK = clave maestra nunca `key_id`, uso exclusivo para `commit_tag`, `M_commit` con `BVCMIT01` | Cerrado en diseño (F-02, C-02); primitiva en C-05, uso en C-06 |
| Sin evidencia adversarial | Alto — falsa sensación de detección | Batería de referencia desechable en Fase 2 y revalidación en Fase 4 con puerta de reapertura (CTO-3, F-03) | **Abierta, bloqueante, F-03/C-04** |
| Cotas de DoS y espacio insuficiente | Medio — agotamiento de disco | Valores registrados: `chunk_size` 1 MiB, `MAX_CHUNK_SIZE` 64 MiB, `MAX_ENTRIES` 100000, ruta 4096, `MAX_FILE_SIZE ≥ 1.3 GB` + margen, espacio ~2× volumen, cotas tempranas (F-05, F-06, BA-V11-07) | **Abierta F-05/C-03** (F-06 cerrado en diseño) |
| Atajo en archivo vacío | Medio — etiqueta no verificada | Sin retorno anticipado y prueba dedicada (F-07) | Abierto |
| Semántica ambigua del commit | Bajo — falsa expectativa de key commitment | Renombrar a «completitud de la secuencia», `M_commit` con `BVCMIT01`, no key commitment (F-08) | Cerrado (F-08) |
| `flags`, `kind` y AAD | Bajo — reinterpretación del formato | Máscara estricta y AAD desde bytes leídos (F-09, F-10) | Abierto |
| Umbral cambiante | Bajo — ambigüedad cifrado/descifrado | Modo por `flags` autenticado (F-11) | Abierto |
| Mensajes contradictorios | Medio — CA-V11-08 y RF-36 verificados en sentidos opuestos | Tabla de clasificación §14.1 (BA-V11-06) | Propuesto |
| `header_len` literal divergente | Medio — rechazo de archivos válidos o aceptación de inválidos | Constante derivada del único serializador, **78 bytes**, prohibido el literal 69 (CTO-2) | Cerrado en diseño (F-06); valores en C-03 |
| Compatibilidad de versiones | Medio — pérdida de lectura de `.enc` v1 | `0x0002` en ambos modos nuevos, analizador separado para v1, sin auto-conversión (BA-V11-03/CTO-5) | Propuesto |
| Promoción atómica de árbol sobre destino existente | Alto — árbol a medias / crash no consistente | Destino inexistente, confirmación explícita con ventana, `fsync` de directorio, P-38 (CTO-4) | Propuesto |
| Bibliotecas no verificadas | Alto — primitiva no confirmada | C1 / C-05 en Fase 2 (F-12) | Abierto, bloqueante |
| [NUEVO] Pérdida de nombres o árbol | Medio — restauración incorrecta | Manifiesto autenticado y CA-V11-02 (B1 cerrada) | Propuesto |
| [NUEVO] Cambios concurrentes en fuentes | Medio — instantánea incoherente | Re-stat, hash, aborto sin salida y hook determinista (BA-V11-05) | Propuesto |
| [NUEVO] Salida parcial de carpeta | Alto — árbol a medias | Directorio de preparación y promoción atómica con destino inexistente | Propuesto |
| [NUEVO] Omisión de archivos nuevos | Bajo — expectativa incorrecta | Advertencia explícita de semántica de instantánea | Propuesto |
| Riesgo de infraestructura del departamento (puertos 0.0.0.0) | Fuera del producto | Registrado en v1.0 §16 y `DECISIONS.md` §28 | Sin cambio |

## 17. Dependencias

- [REQUISITO CONFIRMADO] Generador seguro del SO; biblioteca AES-256-GCM verificada en Fase 2; entorno virtual obligatorio; proceso del Departamento de Ingeniería y sus revisiones (BA, CTO, PM, QA, Seguridad, Code Reviewer).
- [CANDIDATA A VERIFICAR EN FASE 2] AES-GCM, HKDF-Expand, marco de pruebas, utilidades de medición de memoria y bloqueo de archivos, según §11. Ninguna verificada ni instalada.
- [REQUISITO CONFIRMADO] [NUEVO EN v1.1] Dictamen documentado de Seguridad cerrando F-01..F-12 y C-01..C-08, previo a cualquier código de streaming.
- [REQUISITO CONFIRMADO] [NUEVO EN v1.1] Decisión del CO ya tomada sobre cambio de alcance (punto 9) y sobre formato B1 (punto 10), y sustitución de la exclusión v1.0 (punto 11). La publicación en GitHub requiere autorización expresa adicional (`DECISIONS.md` §32).
- [REQUISITO CONFIRMADO] Revisiones BA (`V11-BA-REVIEW.md`) y CTO (`V11-CTO-ARCHITECTURE.md`) recibidas y Resueltas en el ANEXO D de este documento; la resolución documental no sustituye sus dictámenes ni los de Seguridad.
- [RECOMENDACIÓN] [NUEVO EN v1.1] Disponer de un disco de pruebas con espacio suficiente para ≈2× 1.3 GB más margen antes de ejecutar la batería (BA-V11-07).

## 18. Criterios de aceptación

[REQUISITO CONFIRMADO — DECLARACIÓN CONDICIONADA] Los criterios v1.0 CA-01 a CA-15 permanecen vigentes con su verificabilidad condicionada original. Los criterios nuevos son verificables **en su diseño de prueba**, no en su resultado: ninguno se da por superado. Su ejecución exige: (a) cierre de F-01..F-12 y C-01..C-08 por Seguridad; (b) verificación real de bibliotecas (C1/C-05); (c) aprobación del CO (F1-05); y (d) **las decisiones de producto v1.1-3 (metadatos), v1.1-5 (enlaces simbólicos y tipos no regulares), v1.1-6 (semántica de instantánea) y v1.1-8 (cotas `MAX_FILE_SIZE`/`MAX_ENTRIES`), ya registradas en `DECISIONS.md` (Nivel 2)**, que afectan al **resultado observable** de CA-V11-02, CA-V11-08, CA-V11-09 y de RF-30/P-31 respectivamente (BA-V11-02). El cierre de Seguridad no resuelve la verificación de esas decisiones: sus valores numéricos siguen sujetos a validación con datos reales (C-03) y ningún resultado se da por superado. La decisión v1.1-1 (formato) **ya está cerrada como B1** y **ya no condiciona** estos criterios: CA-V11-01, CA-V11-02, CA-V11-04 y P-14/P-27..P-33 se escriben para B1 sin condicionalidad de formato (BA-V11-01). Los valores ya registrados en `DECISIONS.md` (umbral 64 MiB, `chunk_size` 1 MiB, `MAX_CHUNK_SIZE` 64 MiB, `MAX_ENTRIES` 100000, ruta 4096, `MAX_FILE_SIZE ≥ 1.3 GB` y espacio ~2×) se congelan en Fase 3 y siguen sujetos a validación con datos reales (C-03); ningún valor observado se afirma aquí.

- [CA-V11-01 — MEDIBLE — NUEVO] Un archivo de 1.3 GB se cifra y se descifra con SHA-256 del recuperado idéntico al del original. **Configuración de prueba: `MAX_FILE_SIZE ≥ 1.3 GB + margen` (p. ej. ≥ 2 GiB) y espacio libre ≈2× el volumen + margen**, de modo que el criterio no falle por cota antes que por cifrado (BA-V11-07). Evidencia: comando, hash original, hash recuperado, duración (dato informativo, RNF-19), SO y versión real de dependencias.
- [CA-V11-02 — MEDIBLE — NUEVO] Una carpeta de 708 archivos se cifra en el contenedor B1 `.bvault` y se restaura con árbol y nombres intactos: la lista de rutas relativas del destino coincide exactamente con la de origen y el SHA-256 de cada archivo coincide. Se incluyen directorios vacíos si los hubiera. **Antes de cifrar se exige volcar una línea base fechada del origen** —comando, marca de tiempo y lista de rutas relativas con el SHA-256 de cada archivo— y se conserva como evidencia para la comparación posterior (BA-V11-08). La interpretación de «árbol y nombres intactos» respecto de permisos/propietario/fechas depende de la decisión v1.1-3 (BA-V11-02).
- [CA-V11-03 — MEDIBLE — NUEVO] Se rechazan, sin salida y con el **mismo mensaje uniforme de la clase de autenticidad (§14.1)**: clave incorrecta, truncado del último chunk, truncado del commit, manipulación de un chunk, reordenamiento de dos chunks, duplicación de un chunk, inserción de un chunk de otro archivo y bytes añadidos tras el commit. Ningún mensaje revela la causa exacta (RF-36, RNF-17).
- [CA-V11-04 — MEDIBLE — NUEVO] En ninguno de los casos anteriores existe archivo de salida definitivo, directorio de restauración ni temporal huérfano; se registra la inspección del directorio de trabajo antes y después. Se escribe para B1 (un único temporal y un único directorio de preparación); no depende de la decisión de formato, ya cerrada.
- [CA-V11-05 — MEDIBLE — NUEVO] No aparecen claves, contraseñas, nonces ni etiquetas en logs, reportes ni configuración. **Método de detección (BA-V11-04):** se siembra un nonce y una etiqueta de valores conocidos mediante una fixture de RNG controlada / clave de prueba conocida; se busca su representación **hex y Base64** (y el prefijo del nonce truncado) en todos los artefactos generados, además de la contraseña sembrada; el criterio falla si aparece cualquiera de ellos. Se inspeccionan todos los artefactos.
- [CA-V11-06 — MEDIBLE — NUEVO] Cada caso de prueba registra comando ejecutado, entrada, salida observada, código de salida, hash cuando aplique, sistema operativo y versión real de dependencias. Sin ese registro no se considera aprobado. La duración de 1.3 GB se registra solo como dato informativo (RNF-19, no exigible).
- [CA-V11-07 — MEDIBLE — NUEVO — BA-V11-04] Durante el cifrado y descifrado de 1.3 GB, el **pico de RSS del proceso** satisface `RSS_pico ≤ 4 × chunk_size + 64 MiB`. Se mide con `/usr/bin/time -l` (macOS) o `/usr/bin/time -v` (Linux) — `maximum resident set size` — y se registra el comando, el umbral y el **valor observado real**; el criterio falla si el valor excede el umbral. No se usa la expresión `O(chunk_size)` como criterio. Umbrales a validar en Fase 3 con medición real.
- [CA-V11-08 — NUEVO — BA-V11-06] Se rechazan con el **mensaje operativo de la clase «formato/cota» de §14.1** (no con el mensaje uniforme de autenticidad): versión no soportada o desconocida, `flags` con bits reservados, `kind` inválido, `header_len` incoherente, `chunk_size = 0`, `chunk_count` incoherente y tamaño por encima de las cotas, sin degradación ni salida. Las versiones soportadas en v1.1 son **`0x0002` (ambos modos nuevos) y `0x0001` (solo lectura con analizador separado)**; cualquier otra se rechaza. La verificabilidad depende de la decisión v1.1-8 (valor de cota, BA-V11-02).
- [CA-V11-09 — NUEVO — BA-V11-05] Si un archivo de origen desaparece, se renombrado o se modifica durante la operación, la operación aborta y no promueve salida. La condición se provoca de forma **determinista** con el hook de prueba descrito en P-30; la evidencia incluye el registro de activación del hook y el mensaje uniforme de autenticidad. Depende de la decisión v1.1-6 (semántica de instantánea, BA-V11-02).
- [CA-V11-10 — NUEVO] Un archivo vacío se cifra y descifra con SHA-256 coincidente, y la manipulación de su etiqueta o la adición de un byte provocan rechazo (F-07), con el mensaje uniforme de autenticidad.
- [CA-V11-11 — NUEVO] `core/streaming.py` no se invoca desde CLI, servicio ni prueba mientras C-01 a C-08 permanezcan abiertos; se verifica por inspección y se documenta. El mensaje de «streaming no aprobado» pertenece a la clase de estado del producto de §14.1 y queda a revisión de C-08, abierta.
- [CA-V11-12 — NUEVO — BA-V11-03/CTO-5] **Compatibilidad de versiones.** Todo archivo nuevo de v1.1 (modo archivo grande y contenedor de carpeta) lleva `version = 0x0002`. Un `.enc` v1 (`0x0001`) se abre en v1.1 con el analizador separado, produciendo un SHA-256 idéntico al original; el archivo v1 permanece byte a byte intacto (se comparan hash y bytes antes/después) y no se genera ningún fichero convertido. Una versión desconocida se rechaza con mensaje operativo. Prueba P-36.
- [CA-V11-13 — NUEVO — BA-V11-04] Durante el procesamiento del **manifiesto de 708 entradas**, el pico de RSS atribuible al manifiesto satisface `RSS_pico_manifiesto ≤ 64 MiB` y **no crece** al duplicar las entradas a 1416 en una fixture de escalado. Se mide con la misma herramienta de CA-V11-07 y se registran umbral y valores observados. Umbral a validar en Fase 3. Prueba P-27 y su variante de escalado.
- [CA-V11-14 — NUEVO — CTO-4] La promoción del árbol restaurado es atómica **solo con destino inexistente**: se verifica que no queda árbol parcial visible ni temporal huérfano. Si el destino existe, se rechaza por defecto con mensaje operativo; solo con confirmación explícita se sigue la secuencia de respaldo, documentada como no atómica. Se verifica la ejecución de `fsync` de directorio antes y después del renombrado y se ejecuta una prueba de crash-consistency (P-37, P-38).
- [CA-V11-15 — NUEVO — BA-V11-06] La tabla de clasificación de §14.1 se cumple: los errores de la clase de autenticidad producen un mensaje **idéntico** entre todas sus causas; los de formato/cota producen el mensaje operativo, distinto del anterior; ninguno filtra secretos ni causa criptográfica. Pruebas P-15..P-24 y P-36.

## 19. Estrategia de pruebas

[PROPUESTA SUJETA A VALIDACIÓN DEL PM Y DE QA — plan, no ejecutado.]

### 19.1 Pruebas originales (1 a 13)

- [REQUISITO CONFIRMADO] Se mantienen íntegramente las 13 pruebas del BRIEF §13 y de la spec v1.0 §19: cifrado correcto; descifrado correcto; comparación de hash; rechazo de clave incorrecta; manipulación; truncado; rutas inexistentes; archivos vacíos; archivos grandes (bloqueada por la decisión 5 y por F-03); protección ante sobrescrituras; interrupciones; no exposición de claves en logs; pruebas en SO soportados.
- [REQUISITO CONFIRMADO] La prueba 9 sigue en SKIP mientras Seguridad no cierre F-01..F-12 y C-01..C-08. No se afirma resultado.
- [DECISIÓN DEL CO CERRADA] Todas las pruebas nuevas de streaming y carpeta se ejecutan sobre la salida B1. No existe plan de prueba para B2, por ser alternativa descartada (BA-V11-01).

### 19.2 Casos adversariales de streaming (NUEVO EN v1.1, sobre B1)

| ID | Caso | Resultado esperado | CA |
|---|---|---|---|
| P-14 | Cifrar y descifrar un archivo de 1.3 GB con `MAX_FILE_SIZE ≥ 1.3 GB + margen` | Hash idéntico; sin salida parcial; RSS dentro del umbral | CA-V11-01, CA-V11-07 |
| P-15 | Clave incorrecta en streaming | Rechazo, sin salida, mensaje uniforme de autenticidad (§14.1) | CA-V11-03, CA-V11-15 |
| P-16 | Truncar el último chunk | Rechazo, mensaje uniforme | CA-V11-03 |
| P-17 | Eliminar el registro de cierre | Rechazo, mensaje uniforme | CA-V11-03 |
| P-18 | Manipular el contenido de un chunk intermedio | Rechazo en su etiqueta, mensaje uniforme | CA-V11-03 |
| P-19 | Intercambiar dos chunks del mismo tamaño | Rechazo por índice/AAD, mensaje uniforme | CA-V11-03 |
| P-20 | Duplicar un chunk | Rechazo por índice y `chunk_count`, mensaje uniforme | CA-V11-03 |
| P-21 | Insertar un chunk de otro archivo cifrado con la misma clave (fixture de dos archivos con clave común, definida en §19.4) | Rechazo por `H_stream`, mensaje uniforme | CA-V11-03 |
| P-22 | Añadir bytes tras el commit | Rechazo, mensaje uniforme | CA-V11-03 |
| P-23 | Manipular cabecera: versión, suite, `flags`, `kind`, `chunk_size`, `chunk_count`, `header_len` | Rechazo temprano, sin asignación, **mensaje operativo de formato/cota** (§14.1) | CA-V11-08, CA-V11-15 |
| P-24 | `chunk_size = 0` y cotas excedidas | Rechazo sin bucle infinito ni temporal, **mensaje operativo de formato/cota** (§14.1) | CA-V11-08, CA-V11-15 |
| P-25 | Archivo vacío con tag manipulado y con byte añadido | Rechazo en ambos casos, mensaje uniforme | CA-V11-10 |
| P-26 | Reutilizar un commit de otro archivo | Rechazo, mensaje uniforme | CA-V11-03 |
| P-36 | Leer un `.enc` v1.0 (`0x0001`) con la v1.1; luego una versión desconocida | v1: hash idéntico, bytes intactos, sin conversión; versión desconocida: rechazo con mensaje operativo | CA-V11-12, CA-V11-08 |

### 19.3 Casos de carpeta (NUEVO EN v1.1, sobre B1)

| ID | Caso | Resultado esperado | CA |
|---|---|---|---|
| P-27 | Cifrar y restaurar los 708 archivos / 1.3 GB, con línea base fechada de rutas y hashes del origen | Árbol, nombres y hashes idénticos; RSS del manifiesto dentro del umbral | CA-V11-02, CA-V11-13 |
| P-27b | Variante de escalado: manifiesto de 1416 entradas (fixture) | `RSS_pico_manifiesto` no crece frente a 708 entradas | CA-V11-13 |
| P-28 | Comparar la lista de rutas relativas origen/restauración contra la línea base | Igualdad exacta | CA-V11-02 |
| P-29 | Carpeta con subdirectorios y directorios vacíos | Estructura restaurada | CA-V11-02 |
| P-30 | Borrar, renombrar o modificar un archivo durante la operación | Aborto sin salida y mensaje uniforme. **Disparador determinista (BA-V11-05):** un hook de prueba inyectado en `services/folder_service.py` (o fixture controlada equivalente) se activa tras la enumeración y antes del `re-stat`/lectura de la ruta señalada; bloquea la operación en una barrera controlada por QA (archivo de señal o FIFO), QA provoca el borrado/renombrado/modificación y libera la barrera. Sin hook no se considera caso reproducible. El hook solo existe en la compilación de prueba; se verifica su ausencia en producción por inspección estática | CA-V11-09, CA-V11-15 |
| P-31 | Enlace simbólico y ruta que escapa del destino | Rechazo, sin seguimiento, mensaje operativo | RF-30, decisión v1.1-5 |
| P-32 | Manipular el manifiesto o el hash de una entrada | Rechazo, sin árbol restaurado, mensaje uniforme | CA-V11-03, CA-V11-04 |
| P-33 | Fallo en el último chunk de una carpeta | Sin directorio de restauración ni temporales | CA-V11-04 |
| P-34 | Espacio libre insuficiente | Rechazo previo, sin temporales huérfanos, mensaje operativo | RNF-15, RNF-16 |
| P-35 | Sobrescribir un `.bvault` o destino existente sin autorización | Rechazo, mensaje operativo | CA-06, CA-V11-14 |
| P-37 | Restaurar sobre destino existente: sin confirmación y con confirmación explícita | Sin confirmación: rechazo y ventana no iniciada; con confirmación: respaldo documentado, secuencia no atómica advertida | CA-V11-14 |
| P-38 | Crash-consistency: interrumpir durante la promoción del árbol (hook de prueba) | Nunca árbol parcial visible; destino inexistente o completo; temporales limpios; `fsync` de directorio verificado | CA-V11-14 |

### 19.4 Reglas comunes de evidencia

- [REQUISITO CONFIRMADO] Todo caso registra comando, entrada, salida observada, código de salida, hash cuando aplique, SO y versión real de dependencias (CA-V11-06). La duración es dato informativo, no criterio (RNF-19).
- [REQUISITO CONFIRMADO — BA-V11-08] En los casos de carpeta se captura y fecha, **antes de cifrar**, la línea base de rutas relativas y SHA-256 de cada archivo del origen (P-27, P-28). Sin esa línea base la comparación no es reproducible por un auditor.
- [REQUISITO CONFIRMADO — BA-V11-04] Para CA-V11-05 se siembran nonce, etiqueta y contraseña de valores conocidos (fixture de RNG controlada o clave de prueba conocida) y se buscan en hex y Base64 en todos los artefactos. Para CA-V11-07/CA-V11-13 se usa `/usr/bin/time -l` (macOS) o `/usr/bin/time -v` (Linux), registrando comando, umbral y valor observado; para P-21 se define una fixture de dos archivos cifrados con la misma clave.
- [PROPUESTA SUJETA A VALIDACIÓN] Niveles: unitarias (parseo, AAD, cotas, manifiesto, analizador v1/v2, `header_len` derivado), integración (flujos completos) y aceptación (casos anteriores). Verificación estática: la CLI no importa criptografía ni `core/`; el hook de P-30/P-38 no está en la compilación de producción.
- [REQUISITO CONFIRMADO — CTO-3] Ningún caso se ejecuta antes del cierre de C-01 a C-08 y de la verificación de bibliotecas, **salvo la batería de referencia desechable de Fase 2** descrita en §20, que usa una implementación de referencia fuera del producto y **no activa `core/streaming.py`**. Ningún resultado se afirma sin evidencia.

### 19.5 Matriz CA v1.1 ↔ pruebas

| Criterio | Pruebas |
|---|---|
| CA-V11-01 | P-14 |
| CA-V11-02 | P-27, P-28, P-29 (con línea base fechada) |
| CA-V11-03 | P-15 a P-22, P-26, P-32, P-36 (parcial) |
| CA-V11-04 | P-14, P-15 a P-22, P-32, P-33 |
| CA-V11-05 | Todas (inspección de logs con valores sembrados) |
| CA-V11-06 | Todas |
| CA-V11-07 | P-14 |
| CA-V11-08 | P-23, P-24, P-36 |
| CA-V11-09 | P-30 (hook determinista) |
| CA-V11-10 | P-25, prueba 8 original |
| CA-V11-11 | Inspección estática; bloqueo mientras C-01..C-08 abiertos |
| CA-V11-12 | P-36 |
| CA-V11-13 | P-27, P-27b |
| CA-V11-14 | P-35, P-37, P-38 |
| CA-V11-15 | P-15 a P-24, P-36 |

RNF-19 **no aparece** en esta matriz: es objetivo de medición no exigible (BA-V11-09).

## 20. Fases de implementación

[PROPUESTA SUJETA A VALIDACIÓN DEL PM — no autorizada.]

- [REQUISITO CONFIRMADO] Fase 1 — Especificación v1.1: este documento (reelaborada tras BA y CTO). Sin código.
- [REQUISITO CONFIRMADO] Fase 1b — Revisiones BA y CTO de la spec v1.1, con observaciones citadas; resolución documental en el ANEXO D de este mismo archivo. `DECISIONS.md` ya registró los puntos 9, 10 y 11; las decisiones v1.1-3, 5, 6 y 8 siguen pendientes (BA-V11-02).
- [REQUISITO CONFIRMADO] Puerta de Seguridad — **BLOQUEANTE**: dictamen documentado que cierre F-01..F-12 y C-01..C-08. Solo entonces `core/streaming.py` deja de ser espacio reservado.
- [REQUISITO CONFIRMADO] Puerta F1-05 — aprobación explícita del CO previa a escribir código.
- [PROPUESTA SUJETA A VALIDACIÓN — CTO-3] Fase 2 — Verificación de entorno: venv, versiones fijadas, pruebas mínimas y registro real; cierre de C1/C-05. **Secuenciación de C-04 (reescrita):** la batería adversarial de referencia se ejecuta en esta fase con una **implementación de referencia desechable, fuera del producto**, sin activar `core/streaming.py` y sin invocar la CLI; su evidencia sirve para validar el diseño del formato. No se presenta como cierre de C-04: la revalidación definitiva ocurre en Fase 4 con el código del producto. Deciden PM + QA + Seguridad.
- [PROPUESTA SUJETA A VALIDACIÓN] Fase 3 — Diseño detallado, congelación del formato v1.1 y revisión criptográfica (longitudes y `header_len = 78` derivado, cotas registradas, HKDF, manifiesto en flujo, contador global de nonce, política de versionado y lectura v1 con analizador separado). **Puerta de reapertura obligatoria:** si se modifica cualquiera de las fijaciones SF-1..SF-5 de la §15.4 (contador global, presupuesto 2^32, fórmula HKDF, `header_len = 78`, manifiesto en flujo), se **reabre el dictamen de Seguridad antes de escribir código**. El dictamen actual **no autoriza implementación** mientras subsistan F-03, F-04, F-05, F-07, F-12 y C-01, C-03..C-08.
- [PROPUESTA SUJETA A VALIDACIÓN — CTO-3] Fase 4 — Implementación modular de streaming y carpetas, solo tras las puertas anteriores. **Revalidación de la batería adversarial con el código del producto**, con una **puerta de reapertura antes del release**: si cualquier caso falla, se reabre el diseño y se vuelve a someter a Seguridad; no se libera con C-04 abierta.
- [PROPUESTA SUJETA A VALIDACIÓN] Fase 5 — Pruebas 1-13 y P-14 a P-38 (incluidas P-27b, P-36, P-37 y P-38) con evidencia; QA, Seguridad y Code Review.
- [PROPUESTA SUJETA A VALIDACIÓN] Fase 6 — Documentación final y ejecución desde entorno limpio.
- [PROPUESTA SUJETA A VALIDACIÓN] Fase 7 — Auditoría independiente y, solo con autorización expresa adicional, publicación.

## 21. Estimación de complejidad y esfuerzo

[PROPUESTA SUJETA A VALIDACIÓN DEL PM — preliminar, no aprobada.]

- [PROPUESTA SUJETA A VALIDACIÓN] Complejidad global del incremento: **alta**. El formato de streaming concentra la complejidad criptográfica; el modo carpeta añade recorrido, manifiesto, instantánea, promoción atómica de árbol con destino inexistente y crash-consistency; la batería adversarial es extensa y ahora tiene dos puntos de ejecución (referencia desechable y revalidación).
- [PROPUESTA SUJETA A VALIDACIÓN] Desglose:

| Entregable del incremento | Complejidad | Observación |
|---|---|---|
| Spec de 22 secciones + resolución BA/CTO (ANEXO D) | Media | Este documento. |
| Cierre F-01..F-12 / C-01..C-08 | Alta | Depende de Seguridad y CTO; bloqueante; no cerrada aquí. |
| Formato streaming v1.1 (v2, nonce 32+64, HKDF, cotas, AAD, `header_len` derivado) | Alta | División de nonce y HKDF a dictamen de Seguridad. |
| Contenedor y manifiesto de carpeta (B1) | Alta | Canonicalización, instantánea, hook determinista y métrica de memoria. |
| Promoción atómica de árbol | Media-alta | Destino inexistente, `fsync`, crash-consistency (CTO-4). |
| Criterios y plan de pruebas | Media-alta | 13 casos originales + P-14..P-38 y 15 CA. |
| Verificación de bibliotecas | Media | venv, versión fijada, evidencia; C1 abierta. |
| Documentación y auditoría | Media | README, limitaciones, aprobaciones. |

- [PROPUESTA SUJETA A VALIDACIÓN] Esfuerzo en unidades concretas: a fijar por el PM tras resolver las decisiones pendientes y medir rendimiento real. Este Spec Writer no fija cifras sin base verificada. RNF-19 es solo medición informativa sin umbral.
- [SUPUESTO] Los factores de mayor incertidumbre son el dictamen de cierre de Seguridad, la verificación de bibliotecas, la ejecución multiplataforma y las decisiones v1.1-3, 5, 6 y 8.

## 22. Definition of Done

- [REQUISITO CONFIRMADO] El entregable de esta tarea está completo cuando:
  1. Existe `docs/spec/BLACKVAULT-V1.1-SPEC.md` con **las 22 secciones numeradas y con los nombres de la spec v1.0**.
  2. Todo contenido está etiquetado con REQUISITO CONFIRMADO, DECISIÓN DEL CO CERRADA, SUPUESTO, RECOMENDACIÓN, PROPUESTA SUJETA A VALIDACIÓN o PROPUESTA SUJETA A REVISIÓN CRIPTOGRÁFICA, con las variantes definidas; **ninguna biblioteca se declara verificada y todas son CANDIDATA A VERIFICAR EN FASE 2**.
  3. Se indican expresamente las novedades frente a v1.0, la sustitución de la exclusión de directorios y que la spec **no autoriza implementación**.
  4. Streaming permanece bloqueado mientras subsistan F-03, F-04, F-05, F-07, F-12 y C-01, C-03..C-08 más la puerta F1-05; se refleja el cierre en diseño que el dictamen emitió para F-01, F-02, F-06, F-08, F-09, F-10, F-11 y C-02, y **esta reelaboración no cierra ningún hallazgo F ni condición C por sí misma**.
  5. Existe una propuesta de cierre para cada uno de los 12 hallazgos y una ruta para las 8 condiciones.
  6. La decisión de formato B1 está cerrada por el CO y todos los CA y pruebas se escriben para B1; B2 solo se conserva como alternativa descartada con evidencia.
  7. Existe la tabla de clasificación de mensajes (§14.1), la compatibilidad de versiones con analizador separado, la métrica de memoria con umbral/herramienta/valor observado, el hook determinista y la línea base de rutas y hashes del origen.
  8. Los nuevos criterios de aceptación son medibles y el plan de pruebas incluye los 13 casos originales más los casos adversariales y de carpeta, con exigencia de evidencia por caso y sin CA encubierto (RNF-19 retirado como exigible).
  9. Cierra con el registro de decisiones: v1.1-1 **CERRADA** (B1) y v1.1-2..8 **YA REGISTRADAS** en `DECISIONS.md` (Nivel 2) con sus valores, en lenguaje de negocio.
  10. Existe el **ANEXO D** con la resolución trazable de BA-V11-01..10 y CTO-1..5 (acción + sección donde quedó).
  11. No se han programado, instalado ni modificado archivos de código, spec v1.0, BRIEF, actas de revisión ni `DECISIONS.md`; no se afirma prueba ejecutada alguna.
12. Las fijaciones obligatorias del dictamen (§15.4 SF-1..SF-6) están incorporadas y trazadas en el ANEXO D, sección D.3, con la sección donde quedó cada una. Ninguna se ha cerrado por evidencia: F-03, F-04, F-05, F-07, F-12 y C-01, C-03..C-08 siguen abiertos.
13. Toda la documentación conserva que esta spec **no autoriza implementación** y que las bibliotecas son **CANDIDATA A VERIFICAR EN FASE 2**.
- [REQUISITO CONFIRMADO] El producto v1.1 se considera terminado cuando, además de lo anterior, se cumplen CA-01 a CA-15 y CA-V11-01 a CA-V11-15 con evidencia, se cierran las condiciones de Seguridad, se obtienen aprobación de QA, Seguridad y Code Reviewer y se ejecuta desde entorno limpio siguiendo el README.

---

## Decisiones del CO: una cerrada y siete registradas (v1.1-2..8)

[REQUISITO CONFIRMADO — estado verificable en `DECISIONS.md`: v1.1-1 **cerrada por el CO**; v1.1-2..8 **registradas** como decisiones de Nivel 2 (PM con revisión del CTO) con los valores que siguen. Ninguna autoriza implementación y los valores numéricos siguen sujetos a validación con datos reales (C-03).]

**Decisión cerrada (ya no está sujeta a validación):**

1. **Formato de salida para carpetas — CERRADA: B1.** El CO eligió **contenedor único `.bvault` con manifiesto cifrado**, sobre el árbol espejo (`DECISIONS.md` punto 10). Los criterios CA-V11-01/02/04 y las pruebas P-14/P-27..P-33 se escriben para B1 sin condicionalidad; B2 se conserva solo como alternativa descartada con la evidencia de la decisión. La exclusión v1.0 de directorios queda supernumerada por los puntos 9 y 11 (BA-V11-01, BA-V11-10, CTO §2.2).

**Decisiones registradas (Nivel 2; afectan al resultado observable; véase la declaración condicionada de §18):**

2. **Umbral de streaming (v1.1-2) — REGISTRADA: 64 MiB configurable.** `DECISIONS.md` §8/§39 y decisión v1.1-2: el descifrado **no reevalúa el umbral**, usa `kind`/versión de la cabecera (F-11). El contenedor de 1.3 GB usa streaming y el mayor archivo individual (≈10,2 MiB) usa operación única. Revisable solo con medición real (RNF-12). La misma decisión v1.1-2 registra el **presupuesto GCM: contador global monótono por clave, 2^32 invocaciones, reserva atómica crash-safe con quema de rangos** (F-04/C-01 abiertos).
3. **Metadatos del sistema de archivos (v1.1-3) — REGISTRADA: NO se conservan.** Permisos, propietario y fechas quedan fuera en v1.1; se preservan rutas relativas, nombres y contenido; el criterio es «árbol y nombres intactos». **Afecta a CA-V11-02.**
4. **Interfaz (v1.1-4) — REGISTRADA: nuevas opciones [10] Encrypt Folder y [11] Decrypt Folder.** Se conserva el contrato 00-09 sin alteración.
5. **Enlaces simbólicos y tipos no regulares (v1.1-5) — REGISTRADA: rechazo estricto.** Sin seguimiento ni creación; el directorio evaluado contiene 0 enlaces simbólicos, por lo que no se pierde funcionalidad para el caso del CO. **Afecta a RF-30/P-31.**
6. **Semántica de instantánea (v1.1-6) — REGISTRADA.** Los archivos añadidos después de enumerar se **excluyen con advertencia previa**; borrado, renombrado o modificación durante la operación **aborta sin salida** con mensaje uniforme de autenticidad. **Afecta a CA-V11-09.**
7. **Publicación (v1.1-7) — REGISTRADA: decisión separada.** La publicación en GitHub del incremento requiere **autorización expresa adicional del CO** (no incluida en la autorización v1.0 ni en la autorización general; `DECISIONS.md` §32 y decisión v1.1-7). No se publica nada en esta fase.
8. **Espacio y cotas (v1.1-8) — REGISTRADA.** `MAX_FILE_SIZE` configurable con **valor de prueba ≥ 1.3 GB + margen**; comprobación de espacio libre **≈2× el volumen más margen** antes de crear temporales; **`chunk_size` = 1 MiB por defecto**, **`MAX_CHUNK_SIZE` = 64 MiB**, **`MAX_ENTRIES` = 100000** y **longitud máxima de ruta = 4096 bytes**, sujetos a validación con datos reales (C-03). **Afecta a CA-V11-08.**

Regla aplicable: la #1 está **cerrada por el CO**; las #2..#8 están **registradas como decisiones de Nivel 2** en `DECISIONS.md` con revisión del CTO y del PM, y sus valores numéricos se validan con datos reales (C-03). Ninguna decisión autoriza escribir código: queda prohibido escribir o modificar código hasta culminar las condiciones abiertas del dictamen de Seguridad (F-03, F-04, F-05, F-07, F-12 y C-01, C-03..C-08) y la aprobación explícita del CO (F1-05).

---

## ANEXO A — Propuesta de cierre de los hallazgos F-01 a F-12

[PROPUESTA SUJETA A REVISIÓN CRIPTOGRÁFICA — no aprobada por esta spec.] Cada fila es una propuesta de remediación, **no un cierre efectivo realizado por este documento**. El cierre solo se produce con el dictamen documentado de Seguridad (revisor, fecha, alcance, observaciones citadas y veredicto), conforme a CA-09. El dictamen `V11-SEC-DESIGN-DECISION.md` cerró **en diseño** F-01, F-02, F-06, F-08, F-09, F-10 y F-11; **permanecen ABIERTOS F-03, F-04, F-05, F-07 y F-12** por ausencia de evidencia, registro o aprobación. Esta reelaboración no cierra ninguno por sí misma.

| ID | Hallazgo (según `SEC-FORMAT-REVIEW.md`) | Propuesta de cierre (ajustada tras CTO) | Responsable / condición | Sección |
|---|---|---|---|---|
| **F-01** (ALTO) | Construcción XOR propia de nonce sin análisis formal. | **CERRADO EN DISEÑO por el dictamen §2.1.** Patrón publicado: `R` aleatorio de 32 bits + **contador GLOBAL y MONÓTONO POR CLAVE de 64 bits** = 96 bits = 12 bytes (NIST §8.2.1), coherente con `nonce_len = 12`. `R` es solo defensa en profundidad; con `R` por operación la cota sería `q²/2^33`, inaceptable. **64+64 retirada definitivamente** (IV de 16 bytes) y `base XOR (0||i)` **prohibida**. Se conserva `BVCHNK01` en el AAD. La mecánica del contador queda bajo F-04/C-01 (abiertos). | Cybersecurity Engineer + CTO, C-01/F-04 (abiertos) | §7.1, §8 RF-31, §10.3, §12, §15.4 SF-1, §16 |
| **F-02** (ALTO) | Separación de usos de clave del commit sin decidir. | **CERRADO EN DISEÑO por el dictamen §2.3.** Fórmula fijada: `K_commit = HKDF-Expand(PRK, "BLACKVAULT/COMMIT/v1" || key_id || H_stream, 32)`, **PRK = clave maestra, nunca `key_id`** (solo contexto público en `info`), uso exclusivo para `commit_tag`; `M_commit = "BVCMIT01" || H_stream || uint64_be(chunk_count) || tag_N-1`. C-02 cerrada en diseño; primitiva en C-05 y uso en C-06. | Cybersecurity Engineer + CTO, C-05/C-06 (abiertas) | §8 RF-32, §10.3, §12, §15.4 SF-3 |
| **F-03** (ALTO) | Sin ejecución de la batería adversarial; CA-07 y prueba 9 bloqueados. | **Secuenciación corregida (CTO-3):** batería de referencia desechable, fuera del producto y sin activar `core/streaming.py`, en Fase 2 para validar el diseño; **revalidación con el código del producto en Fase 4** y puerta de reapertura antes del release. Sin acta de QA y Seguridad no se afirma detección alguna. | QA + Cybersecurity Engineer + PM, C-04 | §19.2, §19.3, §19.4, §20, CA-V11-03 |
| **F-04** (MEDIO) | Cotas por archivo pero no presupuesto de invocaciones GCM por clave. | **ABIERTO por evidencia (dictamen §4).** Presupuesto efectivo **2^32 invocaciones por clave = `min(2^64, 2^32)`**; contador **global y monótono por clave**; rotación **antes** del límite con margen; invocación del commit contabilizada en su clave y `K_commit` contabilizada aparte; reserva **atómica y crash-safe** con `fsync` antes del primer chunk; si el proceso muere tras reservar, **el rango se consume y nunca se reutiliza**; dos reservadores concurrentes **se serializan o fallan rápido**; archivos por clave acotados. Decisión v1.1-2 registrada, pero mecánica sin implementar ni probar: C-01 y C-04 abiertas. | CTO + Seguridad + PM, C-01/C-04 (abiertas) | §10.3, §12, §15.4 SF-2, §16, decisión v1.1-2 |
| **F-05** (MEDIO) | `MAX_FILE_SIZE = 1 TiB` sin control de espacio ni verificación de limpieza. | Comprobar espacio libre con margen (~2× volumen) antes del temporal; `MAX_FILE_SIZE` configurable con valor conservador y **de prueba ≥ 1.3 GB + margen** (BA-V11-07); verificar en P-34 que el rechazo por espacio no deja temporal huérfano. | CTO + Senior Backend Engineer + QA, C-03 | §9 RNF-15, §16, CA-V11-01, decisión v1.1-8 |
| **F-06** (MEDIO) | Falta validación temprana de cotas en descifrado. | **CERRADO EN DISEÑO por el dictamen §4.** Validar antes de cualquier bucle o asignación: `1 <= chunk_size <= MAX_CHUNK_SIZE`, `plaintext_len <= MAX_FILE_SIZE`, `N == ceil(plaintext_len/chunk_size)`, `chunk_count == N`, **`header_len == 78` derivado de la única serialización canónica (prohibido el literal 69)** y `metadata_len == 0` (CTO-2). Cualquier incoherencia se rechaza sin asignar memoria ni escribir. Valores numéricos finales en C-03. | CTO + Senior Backend Engineer + QA, C-03/C-06 (abiertas) | §8 RF-34, §10.3, §12, §15.4 SF-4, P-24 |
| **F-07** (MEDIO) | Posible atajo que omita `open()` con cuerpo vacío. | Prohibir retornos anticipados por longitud cero: verificar `tag_0` y `commit_tag` también con `N = 1` y `clen_0 = 0`. Prueba obligatoria P-25: manipular el tag de un archivo vacío y añadir un byte tras `plaintext_len = 0`; ambos deben rechazarse con mensaje uniforme. | Seguridad + QA, C-04 | §8 RF-35, CA-V11-10 |
| **F-08** (BAJO) | «Registro de compromiso» interpretable como key commitment. | Renombrar y documentar el artefacto como **«prueba de completitud de la secuencia de chunks»**: vincula `chunk_count`, `tag_N-1` y la cabecera; **no** compromete la clave, porque AES-GCM no es un AEAD comprometido. Si el CO exigiera key-commitment, se abre una decisión separada. | Seguridad, C-02 | §10.3, §15.1 |
| **F-09** (BAJO) | Bits reservados de `flags` sin rechazo explícito. | Comparación estricta: `flags` debe ser exactamente el valor del modo correspondiente; cualquier otro valor se rechaza como formato no soportado con el **mensaje operativo de §14.1**, sin degradación (CA-14). Se añade `kind` para no sobrecargar `flags`. El mensaje de «streaming no aprobado» queda a revisión de C-08. | Code Reviewer + Seguridad, C-06/C-08 | §8 RF-33, §14.1, P-23 |
| **F-10** (BAJO) | Regla de AAD desde bytes leídos no repetida en streaming. | Extender literalmente la regla: `H_stream` en `AAD_i` y en `M_commit` debe ser copia byte a byte de la cabecera leída, jamás re-serialización de campos interpretados; comparar la serialización canónica esperada con la observada antes de usar cualquier campo para control de flujo. | Code Reviewer + Seguridad, C-06 | §10.3, §12 |
| **F-11** (BAJO) | Ambigüedad del umbral entre cifrado y descifrado. | Establecer que el umbral es **solo** decisión de enrutamiento en cifrado; en descifrado el modo se determina por `flags` autenticado, `kind` y `header_len`, sin reevaluar configuración. **`version = 0x0002` para ambos modos nuevos y lectura v1 con analizador separado, sin auto-conversión (CTO-5/BA-V11-03).** | PM + CTO, C-07 | §7.1, §8 RF-25/RF-37, §12, decisión v1.1-2 |
| **F-12** (MEDIO) | Ninguna biblioteca AES-GCM verificada. | Cerrar C1 antes de escribir código: venv, versión fijada, instalación de `cryptography`/AESGCM, prueba mínima de ida y vuelta y de fallo de autenticación, con registro de versión, comando, salida y SO. Hasta entonces, **CANDIDATA A VERIFICAR EN FASE 2**. Un `import` existente no es verificación. | Senior Backend Engineer + CTO, C-05 | §11, §17, §20 |

**Cobertura:** 12 de 12 hallazgos disponen de propuesta de cierre (3 ALTO, 5 MEDIO, 4 BAJO). Según el dictamen `V11-SEC-DESIGN-DECISION.md`: **7 cerrados en diseño** (F-01, F-02, F-06, F-08, F-09, F-10, F-11) y **5 ABIERTOS por evidencia/registro** (F-03, F-04, F-05, F-07, F-12). **Esta spec no cierra ninguno por sí misma.**

## ANEXO B — Condiciones C-01 a C-08: estado y ruta de cierre

[PROPUESTA SUJETA A VALIDACIÓN — estado según el dictamen `V11-SEC-DESIGN-DECISION.md` §5. **Esta spec no da por cumplida ninguna condición por sí misma**; se limita a reflejar el cierre en diseño emitido por Seguridad.]

| Condición | Contenido | Estado (dictamen) | Ruta de cierre en esta spec |
|---|---|---|---|
| **C-01** | Construcción de nonce resuelta (publicada o argumento formal firmado); F-01 y F-04 cerrados. | **ABIERTA** (F-04 abierto; contador global/crash-safe sin implementar ni probar; corrección de Fase 3 pendiente) | Anexo A F-01/F-04; §8 RF-31; §10.3; §12; §15.4 SF-1/SF-2 |
| **C-02** | Separación de usos de clave del commit resuelta; F-02 cerrado. | **CERRADA (diseño)** por el dictamen; C-05 y C-06 siguen abiertas | Anexo A F-02/F-08; §8 RF-32; §10.3; §12; §15.4 SF-3 |
| **C-03** | Cotas de DoS validadas con datos reales; F-05 y F-06 cerrados. | **ABIERTA** (F-05 abierto; sin medición real ni valores validados) | Anexo A F-05/F-06; §9 RNF-15; §10.3 (`header_len` derivado, 78); §15.4 SF-4; P-24/P-34 |
| **C-04** | Batería adversarial ejecutada con evidencia. | **ABIERTA** (ningún caso ejecutado; F-03 y F-07 abiertos) | §19.2, §19.3, §19.4 (batería de referencia desechable en Fase 2 + revalidación en Fase 4 con puerta de reapertura, CTO-3); §20; CA-V11-03 |
| **C-05** | C1 cerrada: biblioteca AES-GCM verificada en venv (incluye HKDF-Expand). | **ABIERTA** (F-12 abierto; ninguna biblioteca verificada) | §11, Anexo A F-12; todas las bibliotecas **CANDIDATA A VERIFICAR EN FASE 2** |
| **C-06** | Revisión de código de parseo canónico, AAD desde bytes leídos, máscara de `flags`, `header_len` derivado, sin re-salida antes de verificar y errores uniformes. | **ABIERTA** (no hay código v1.1 que revisar) | Anexo A F-09/F-10/F-11; §14.1 (tabla de clasificación) |
| **C-07** | Decisiones registradas en `DECISIONS.md`, limitación documentada y aprobación del CO (F1-05 y C5). | **ABIERTA** (F1-05 no concedida) | Decisión v1.1-1 CERRADA (B1); v1.1-2..8 **YA REGISTRADAS** en `DECISIONS.md`; §20; BA-V11-02 en §18 |
| **C-08** | Confirmación documentada de error indistinguible entre clave incorrecta, manipulación, índice y commit. | **ABIERTA** (existe la tabla, falta el acta de confirmación) | §8 RF-36; §14.1 (clase de autenticidad; mensaje de «streaming no aprobado» a revisión); CA-V11-03/15 |

Mientras cualquiera de C-01, C-03..C-08 permanezca abierta, rige lo previsto en `F2-STREAMING-FORMAT.md` §6.1 y en el dictamen: `core/streaming.py` sin funcionalidad, sin invocación desde CLI, servicio ni prueba, CA-07 y prueba 9 en SKIP. Esta spec **no autoriza implementación** y todas las bibliotecas permanecen **CANDIDATA A VERIFICAR EN FASE 2**.

## ANEXO C — Trazabilidad del incremento

| Elemento v1.1 | Origen | Destino en este documento |
|---|---|---|
| Cambio de alcance del CO | `DECISIONS.md` §31-32 (punto 9) | §2, §3, §6.2, decisión #1 cerrada |
| Decisión de formato B1 | `DECISIONS.md` punto 10 (§33) | Control del documento, §1, §2, §6.1, §7.2, RF-26, §18, CA-V11-01/02/04, §19.1 |
| Sustitución de la exclusión v1.0 | `DECISIONS.md` punto 11 (§34) | Control del documento, §3, §6.2 |
| Verificación del directorio (708 archivos, 1.3 GB) | Comandos de solo lectura sobre la ruta | Estado real verificado; §3, CA-V11-01/02 |
| Rechazo de v1.0 a directorios y a >64 MiB | `DECISIONS.md` §8/§39, spec v1.0 §6.2 | §3, decisión #2 pendiente |
| Formato streaming y cotas | `F2-STREAMING-FORMAT.md` §1-§5 | §10, §12, §19.2 |
| 12 hallazgos y 8 condiciones | `SEC-FORMAT-REVIEW.md` §4-§5 | Anexo A, Anexo B |
| 10 hallazgos BA | `V11-BA-REVIEW.md` §3 | ANEXO D (sección D.1) |
| 5 incidencias CTO | `V11-CTO-ARCHITECTURE.md` §1, §2.2, §4.1 | ANEXO D (sección D.2) |
| 13 pruebas obligatorias | `BRIEF.md` §13 | §19.1 |
| Gobernanza y no verificación | `BRIEF.md` §11, C1/C5 | Regla de bloqueo, §11, §15.2, §20, §22 |
| Dictamen de Seguridad sobre el diseño corregido | `docs/reviews/V11-SEC-DESIGN-DECISION.md` §1-§3, §4, §5, §6 | Regla de bloqueo, §15.2, §15.4, Anexo A, Anexo B, ANEXO D D.3 |
| Fijaciones obligatorias de Seguridad (contador global, 2^32, HKDF, 78, manifiesto en flujo, reapertura) | `V11-SEC-DESIGN-DECISION.md` §2.1-§2.4 y §6.1 | §8 RF-31/RF-32/RF-34, §10.3, §12, §15.4 SF-1..SF-6, §20, §22, ANEXO D D.3 |
| Decisiones v1.1-2..8 registradas | `DECISIONS.md` §36-§43 (Nivel 2) | §6.1, §9 RNF-15, §10.3, §18, §20, «Decisiones del CO», Anexo B C-07 |

---

Cierre: este documento es una propuesta en revisión. **No autoriza implementación**, no declara tecnología verificada (todas las bibliotecas son **CANDIDATA A VERIFICAR EN FASE 2**), no afirma prueba ejecutada y **no cierra ningún hallazgo F ni condición C por sí misma**: refleja el cierre en diseño que el dictamen de Seguridad ya emitió (F-01, F-02, F-06, F-08, F-09, F-10, F-11 y C-02) y mantiene **abiertos** **F-03, F-04, F-05, F-07, F-12** y **C-01, C-03, C-04, C-05, C-06, C-07, C-08** por evidencia, registro o aprobación. Tampoco modifica BRIEF, spec v1.0, actas de revisión ni `DECISIONS.md`, y no sustituye la aprobación explícita del CO (F1-05). La decisión de formato B1 y la sustitución de la exclusión v1.0 sí están cerradas por decisión del CO y así se registran.

---

## ANEXO D — Resolución de hallazgos BA-V11-01..10 y CTO-1..5

[RESOLUCIÓN DOCUMENTAL. Cada fila indica la acción aplicada y la sección donde quedó. Las decisiones de Seguridad F-01..F-12 y C-01..C-08 **no se cierran aquí**; el cierre en diseño de F-01, F-02, F-06, F-08, F-09, F-10, F-11 y C-02 compete al dictamen de Seguridad ya emitido, y F-03, F-04, F-05, F-07, F-12 y C-01, C-03..C-08 siguen abiertos. Las decisiones de producto v1.1-1 está cerrada por el CO y v1.1-2..8 **ya están registradas** en `DECISIONS.md`. La sección **D.3** traza las fijaciones obligatorias de Seguridad.]

### D.1 — Hallazgos del Business Analyst

| ID | Acción aplicada | Sección(es) donde quedó | Estado |
|---|---|---|---|
| **BA-V11-01** (ALTO) | Cerrar el formato como **B1 aprobada por el CO** (`DECISIONS.md` punto 10); quitar la condicionalidad de CA-V11-01/02/04 y de P-14/P-27..P-33; B2 solo como alternativa descartada con evidencia. | Control del documento; §1; §2; §6.1; §6.2; §7.2 (tabla); RF-26; §18 (declaración); §19.1; decisión #1; Anexo C. | Resuelto |
| **BA-V11-02** (MEDIO) | Incluir en la declaración condicionada de §18 las decisiones **v1.1-3, 5, 6 y 8** por afectar al resultado observable; reflejarlas en CA-V11-02/08/09, RF-30/P-31 y decisiones #3/#5/#6/#8. | §18 (declaración y CA-V11-02/08/09); §6.2; §14; §16; decisiones #3, #5, #6, #8; Anexo B C-07. | Resuelto |
| **BA-V11-03** (MEDIO) | Definir compatibilidad: **`0x0002` para ambos modos nuevos**, lectura de `.enc` v1 (`0x0001`) con **analizador separado**, sin degradación ni auto-conversión; añadir **CA-V11-12** y la prueba **P-36**. | §6.1; §7.1; §7.3; RF-37; §10.3; §12; §13; §15.1; §18 CA-V11-08/12; §19.2 P-36; §19.4/§19.5; Anexo A F-11; CTO-5. | Resuelto |
| **BA-V11-04** (MEDIO) | Sustituir `O(chunk_size)` por pico de RSS con umbral `≤ 4×chunk_size + 64 MiB`, herramienta (`/usr/bin/time -l`/`-v`) y valor observado a registrar; **CA-V11-13** para el manifiesto de 708 entradas; detección de nonce/etiqueta **sembrando valores conocidos** y buscándolos en hex/Base64. | §9 RNF-14; §11; §18 CA-V11-05/07/13; §19.4; §19.5; §22 punto 7. | Resuelto |
| **BA-V11-05** (MEDIO) | Añadir a **P-30** un disparador determinista: hook de prueba en `services/folder_service.py` (o fixture controlada) con barrera controlada por QA tras la enumeración y antes del `re-stat`; ausencia verificada en producción. | §6.1; RF-28; §13; §18 CA-V11-09; §19.3 P-30; §19.4; §19.5. | Resuelto |
| **BA-V11-06** (MEDIO) | Publicar la **tabla de clasificación de mensajes** (formato/cota → operativo; autenticidad → uniforme; estado → operativo documentado) y reflejarla en CA-V11-08, RF-36, RNF-17 y P-23/P-24. | §14.1 (tabla); §8 RF-33/RF-36; §9 RNF-17; §18 CA-V11-03/08/15; §19.2 P-23/P-24; §19.3 P-30; §16; Anexo B C-06/C-08. | Resuelto |
| **BA-V11-07** (BAJO) | Fijar **`MAX_FILE_SIZE` de prueba ≥ 1.3 GB + margen** y espacio ≈2× volumen, para CA-V11-01. | Control del documento; §6.1; §9 RNF-15; §10.3; §17; §18 CA-V11-01; §19.2 P-14; Anexo A F-05; decisión #8. | Resuelto |
| **BA-V11-08** (BAJO) | Exigir **volcado de línea base fechada de rutas relativas y SHA-256 del origen antes de cifrar**. | §18 CA-V11-02; §19.3 P-27/P-28; §19.4; §19.5; §22 punto 7. | Resuelto |
| **BA-V11-09** (BAJO) | Retirar **RNF-19** como requisito exigible y convertirlo en **objetivo de medición sin umbral**, fuera de la matriz CA. | Convenciones; §9 RNF-19; §18 CA-V11-01/06; §19.4; §19.5 (nota); §21. | Resuelto |
| **BA-V11-10** (BAJO) | Frase explícita de sustitución: la exclusión v1.0 de directorios (§6.2 / `DECISIONS.md` §38) queda **supernumerada** por los puntos 9 y 11. | Control del documento; §3; §6.2; decisión #1; Anexo C. | Resuelto |

### D.2 — Incidencias del CTO

| ID | Acción aplicada | Sección(es) donde quedó | Estado |
|---|---|---|---|
| **CTO-1** (DIMENSIONAL, BLOCKING) | Eliminar la recomendación de nonce `R` de 64 bits + contador de 64 bits (IV de 16 bytes, incompatible con `nonce_len = 12`); proponer solo **prefijo aleatorio de 32 bits + contador de 64 bits (96 bits)** según NIST SP 800-38D §8.2.1; la división exacta queda a dictamen de Seguridad (C-01). | Convenciones «Qué es nuevo» fila 4; §6.1; §8 RF-31; §10.3; §12; §16; Anexo A F-01; Anexo B C-01. | Resuelto (C-01 sigue abierta) |
| **CTO-2** (CONSTANTE, BLOCKING) | `header_len` **no literal 69**: se deriva de la única función de serialización canónica; con el estado actual son **78 bytes** por `kind` y `entry_count`; validación antes de bucles; valor definitivo en Fase 3 con revisión criptográfica. | §8 RF-34; §10.1 (`integrity/format.py`); §10.3; §12; §14.1; §16; §19.4; Anexo A F-06; Anexo B C-03/C-06. | Resuelto |
| **CTO-3** (SECUENCIACIÓN, BLOCKING) | Reordenar C-04: **batería adversarial de referencia desechable fuera del producto en Fase 2**, sin activar `core/streaming.py`; **revalidación en Fase 4** con puerta de reapertura antes del release. | §16; §19.4; §20 (Fase 2 y Fase 4); §21; Anexo A F-03; Anexo B C-04. | Resuelto (C-04 sigue abierta) |
| **CTO-4** (ATOMICIDAD, feasibility) | Promoción atómica de árbol **solo si el destino no existe**; si existe, rechazo o confirmación explícita con ventana documentada; `fsync` de directorio antes y después; prueba de crash-consistency **P-38**; `AtomicTreeWriter` separado (decisión Nivel 2). | §6.1; §7.2; RF-29/RF-38; §9 RNF-16; §10.1; §14; §16; §18 CA-V11-14; §19.3 P-35/P-37/P-38; §19.5; §21. | Resuelto (decisión operativa del PM pendiente) |
| **CTO-5** (COMPATIBILIDAD) | **`version = 0x0002` para ambos modos nuevos**; lectura de `.enc` v1 con analizador separado; **nunca auto-convertir**; se resuelve junto con BA-V11-03 (CA-V11-12, P-36). | §6.1; §7.1; §7.3; RF-25/RF-37; §10.3; §12; §13; §15.1; §18 CA-V11-08/12; §19.2 P-36; Anexo A F-11. | Resuelto |

**Total resuelto (BA/CTO):** 15 hallazgos (10 BA + 5 CTO). **Pendiente y fuera de esta spec:** el cierre por evidencia de F-03, F-04, F-05, F-07, F-12 y C-01, C-03, C-04, C-05, C-06, C-07, C-08, la verificación real de bibliotecas (C1/C-05) y la puerta F1-05; las decisiones v1.1-2..8 **ya están registradas** en `DECISIONS.md`. Esta resolución es documental y **no autoriza implementación**.

### D.3 — Fijaciones obligatorias del dictamen de Seguridad (trazabilidad)

[Correcciones impuestas por `docs/reviews/V11-SEC-DESIGN-DECISION.md` §2 y §3. Cada fila indica la fijación y la sección donde quedó escrita. **Ninguna se cierra por evidencia en esta spec**: F-03, F-04, F-05, F-07, F-12 y C-01, C-03..C-08 permanecen abiertos. Cualquier cambio de estas fijaciones en Fase 3 **reabre el dictamen antes de escribir código**.]

| # | Fijación obligatoria de Seguridad | Sección(es) donde quedó | Estado |
|---|---|---|---|
| SF-1 | **Nonce:** 32 bits aleatorios + 64 bits de contador = 96 bits = 12 bytes; contador **global y monótono por clave, nunca reiniciado por operación**; `R` solo defensa en profundidad; con `R` por operación la cota sería `q²/2^33`, inaceptable; 64+64 y `base XOR (0||i)` retiradas/prohibidas. | Convenciones; «Qué es nuevo» fila 4; §6.2; §8 RF-31; §10.3; §12; §15.1; §15.4 SF-1; §16; Anexo A F-01; Anexo B C-01. | F-01 cerrado en diseño; **F-04/C-01 abiertos** |
| SF-2 | **Presupuesto GCM:** 2^32 invocaciones por clave = `min(2^64, 2^32)`; rotación anticipada con margen; commit contabilizado y `K_commit` aparte; reserva **atómica crash-safe** con `fsync`; rango quemado y nunca reutilizado si muere el proceso; reservadores concurrentes serializados o fail-fast; archivos por clave acotados. | «Qué es nuevo» fila 6; §10.3; §12; §15.1; §15.4 SF-2; §16; Anexo A F-04; decisión v1.1-2. | **F-04/C-01 abiertos** (evidencia) |
| SF-3 | **Commit:** `PRK` = clave maestra nunca `key_id`; `K_commit = HKDF-Expand(PRK, "BLACKVAULT/COMMIT/v1" || key_id || H_stream, 32)`; `key_id` solo contexto público; uso exclusivo para `commit_tag`; `M_commit = "BVCMIT01" || H_stream || uint64_be(chunk_count) || tag_N-1`; completitud de secuencia, **no key commitment**. | «Qué es nuevo» fila 5; §8 RF-32; §10.3; §12; §15.1; §15.4 SF-3; §16; Anexo A F-02/F-08; Anexo B C-02. | F-02/F-08/C-02 cerrados en diseño; **C-05/C-06 abiertas** |
| SF-4 | **`header_len`:** 78 bytes derivados de la única serialización canónica (`8+2+1+1+1+16+1+12+4+8+4+8+8+4`); **prohibido el literal 69**. | «Qué es nuevo» fila 16; §8 RF-34; §10.1; §10.3; §12; §14.1; §15.4 SF-4; §16; Anexo A F-06; Anexo B C-03/C-06. | F-06 cerrado en diseño; valores en **C-03 abierta** |
| SF-5 | **Manifiesto:** viaja **dentro del flujo de chunks**, nunca en `metadata`; **`metadata_len = 0`**. | «Qué es nuevo» fila 17; §7.2; §10.3; §12; §15.4 SF-5. | Diseño cerrado; verificación en **C-04 abierta** |
| SF-6 | **Reapertura:** cualquier cambio de SF-1..SF-5 en Fase 3 **reabre el dictamen de Seguridad antes de escribir código**. | Convenciones; §15.4 SF-6; §20 (Fase 3); §22 punto 12; esta sección D.3. | Regla vigente, no autoriza implementación |
| SF-7 | **Decisiones v1.1-2..8 registradas:** umbral 64 MiB; sin metadatos FS; opciones [10]/[11]; rechazo de symlinks; política de instantánea; publicación separada con autorización expresa; `chunk_size` 1 MiB, `MAX_CHUNK_SIZE` 64 MiB, `MAX_ENTRIES` 100000, ruta 4096, `MAX_FILE_SIZE ≥ 1.3 GB` y espacio ~2×. | «Qué es nuevo» fila 18; §6.1; §9 RNF-15; §10.3; §18; §20; «Decisiones del CO»; Anexo B C-07; Anexo C. | Registradas en `DECISIONS.md`; valores en **C-03 abierta** |
| SF-8 | **Estado de cierre:** no cerrar F-03, F-04, F-05, F-07, F-12 ni C-01, C-03..C-08; mantener la frase de que la spec **no autoriza implementación** y que las bibliotecas son **CANDIDATA A VERIFICAR EN FASE 2**. | Control del documento; regla de bloqueo; §11; §15.2; §15.4; §20; §22; Anexo A; Anexo B; cierre del documento. | **Abiertos por evidencia** |
