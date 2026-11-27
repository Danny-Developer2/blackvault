# BLACKVAULT — Revisión del Business Analyst (FASE 1)

- Revisor: Business Analyst, Departamento de Ingeniería (Hermes).
- Fecha: 2026-11-27.
- Modo: lectura de requisitos. No se ha programado, instalado ni modificado `BRIEF.md` ni `BLACKVAULT-SPEC.md`.
- Documento revisado: `docs/spec/BLACKVAULT-SPEC.md` (22 secciones + hallazgo inicial + convenciones + decisiones pendientes).
- Fuente de verdad para el contraste: `docs/spec/BRIEF.md` (§1-§15).
- Enfoque: cobertura de requisitos de negocio y verificabilidad de criterios de aceptación. La arquitectura se remite al CTO/Software Architect.

---

## 1. Veredicto

**REQUIERE AJUSTES.**

La spec cubre la totalidad de los bloques exigidos por el BRIEF (objetivo, 9 funciones, menú de 10 opciones, identidad visual, criptografía, ambos flujos, gestión de claves, arquitectura, amenazas, gobernanza, 9 entregables, 13 pruebas y criterios de aceptación), con 22 secciones efectivas y trazabilidad explícita mediante etiquetas. No hay bloques AUSENTES.

No se aprueba en su forma actual por tres razones de fondo:

1. La sección 18 afirma que **todos** los criterios son verificables cuando varios no lo son sin decisiones del CO o sin umbrales definidos (CA-02, CA-04, CA-07, CA-10).
2. Tres decisiones pendientes (multiplataforma de la primera entrega, formato autenticado para archivos grandes, habilitación de Argon2id) **modifican el alcance confirmado** y condicionan CA-01/CA-07/CA-08 y las pruebas 9 y 13.
3. El entregable 4 del CO («selección justificada de bibliotecas») no está cerrado: la spec presenta candidatas, no una selección.

Ningún hallazgo impide la revisión del CTO ni la consolidación del PM; los ajustes son locales y no requieren reescribir la spec.

---

## 2. Matriz de cobertura (BRIEF → SPEC)

| # | Bloque del BRIEF | Sección(es) de la spec que lo cubre | Estado | Observación |
|---|---|---|---|---|
| 1 | Objetivo (BRIEF §1: CLI 100 %, sin GUI/web, multiplataforma, calidad profesional y auditoría) | §1, §2, §4, §5, RNF-07/RNF-09 | CUMPLE | El matiz «primera entrega» no está en el BRIEF; ver H-03. |
| 2 | Funciones (BRIEF §2, 9 funciones) | §5, §7, §8 (RF-01 a RF-22), §6.1 | CUMPLE | Las 9 funciones tienen RF o funcionalidad dedicada. Sin CA propio para las advertencias (H-06). |
| 3 | Menú de 10 opciones (BRIEF §4: [01]-[09], [00]) | §2, §7 ([00] a [09]), RF-21, §14, CA-01 | CUMPLE | Nombres y orden idénticos al BRIEF; cada opción con módulo y validaciones. |
| 4 | Identidad visual (BRIEF §3: banner ASCII, colores, panel, menú, progreso, mensajes, separadores, animaciones) | §14, §5, §7, CA-02 | CUMPLE | «Animaciones discretas» sin umbral verificable (H-02). El banner no se reproduce literalmente (H-13). |
| 5 | Criptografía (BRIEF §5: AES-256-GCM, RNG del SO, nonce, Argon2id condicionado, sin algoritmos propios, autenticidad, rechazo, versionado, sin secretos en logs, Base64) | §8 (RF-01/02/03/04/05/11/12/18/19), RNF-01/02, §12, §15.3 | CUMPLE | Argon2id queda como modalidad opcional, coherente con «únicamente si se habilita». Habilitación en v1 pendiente (H-11). |
| 6 | Flujo de cifrado (BRIEF §6) | §7 [01], RF-07 a RF-10, §14, CA-06 | CUMPLE | Secuencia, `.enc`, advertencia previa, original intacto y no sobrescritura reproducidos. |
| 7 | Flujo de descifrado (BRIEF §7) | §7 [02], RF-11/RF-12, CA-05 | CUMPLE | Incluye cancelación sin salida parcial. |
| 8 | Gestión de claves (BRIEF §8) | §15.2, §8 (RF-04/05/14/15/16/17), §12, §9 (RNF-02/03) | CUMPLE | «Permisos restrictivos» sin definición objetiva (H-09); almacén sin ubicación (H-09). |
| 9 | Arquitectura (BRIEF §9: 10 áreas mínimas, CLI sin cripto directa, propuesta del CTO) | §10.1, §10.2, RNF-08, §13 | CUMPLE | Presentada como PROPUESTA SUJETA A VALIDACIÓN del CTO, que es quien la revisa. |
| 10 | Amenazas y manejo de archivos (BRIEF §10) | §15.1, RNF-04/05/06, RF-23, §12, §16, decisiones 5 y 6 | PARCIAL | Amenazas listadas y controles propuestos; el formato por bloques sigue sin definir, por lo que CA-07 y prueba 9 no son verificables (H-01). |
| 11 | Gobernanza y restricciones (BRIEF §11, 12 reglas) | §2, §3, RNF-11, §20 (F1-05), §22, cierre | CUMPLE | Las 12 reglas aparecen; F1-05 se mantiene como puerta bloqueante. |
| 12 | 9 entregables del CO (BRIEF §12) | §1-§22 (1), §10.1 (2), §10.2 (3), §11 (4), §15.1 (5), §15.2 (6), §19 (7), §16 (8), §20+§21 (9) | PARCIAL | Los 9 están representados, pero el entregable 4 no cierra una selección (H-04) y los entregables 2-9 siguen como propuestas no aprobadas, lo cual es correcto para Fase 1. |
| 13 | 13 pruebas obligatorias (BRIEF §13) | §19 (pruebas 1-13), CA-08 | PARCIAL | Las 13 están enumeradas una a una. Cuatro carecen de resultado esperado o de preparación previa: pruebas 8, 9, 13 y nonce/reutilización (H-01, H-07, H-08, H-10). |
| 14 | Criterios de aceptación (BRIEF §14, 11 items) | §18 (CA-01 a CA-11), §22 | PARCIAL | Cobertura uno a uno de los 11 items del BRIEF; cinco criterios no son verificables tal como están redactados (H-01, H-02, H-05, H-09, H-10). |

Resumen: **11 CUMPLE · 3 PARCIAL · 0 AUSENTE** sobre 14 bloques. Ningún hallazgo de cobertura bloquea la Fase 1; los parciales son de verificabilidad.

---

## 3. Hallazgos numerados

Convención: **OBSERVADO** = cita literal de la spec o del BRIEF. **SUPUESTO** = interpretación del revisor, no confirmada por el CO.

### H-01 — ALTO — CA-07 y prueba 9 dependen de un formato que la spec no define

- OBSERVADO, §18 CA-07 (l. 288): «Los archivos grandes se manejan de forma segura con un formato autenticado definido y revisado.»
- OBSERVADO, §19 prueba 9 (l. 307): «Archivos grandes: procesamiento seguro con formato autenticado.»
- OBSERVADO, cierre decisión 5 (l. 376): «Formato autenticado para archivos grandes. Definir el esquema de procesamiento por bloques tras revisión criptográfica.»
- OBSERVADO, RF-23 (l. 126): «[...] definición pendiente del CO».
- Impacto: no existe hoy un artefacto contra el cual verificar CA-07 ni la prueba 9. La spec exige el resultado sin haber fijado la condición de entrada.
- SUPUESTO: si la decisión 5 se resuelve después de la implementación, el CA-07 y la prueba 9 podrían reinterpretarse a posteriori, debilitando la evidencia de QA.

### H-02 — ALTO — Afirmación global de verificabilidad incompatible con sus propios criterios

- OBSERVADO, encabezado de §18 (l. 280): «todos los criterios son verificables y están alineados con las 13 pruebas obligatorias del BRIEF §13».
- OBSERVADO en contradicción con:
  - CA-02 (l. 283): «[...] separadores y animaciones discretas» — sin umbral ni prueba.
  - CA-04 (l. 285): «[...] con permisos restrictivos y metadatos completos» — sin definir «restrictivos» ni «completos».
  - CA-07 (l. 288): «formato autenticado definido y revisado» — ver H-01.
  - CA-09 (l. 290): «aprobación documentada de QA, Seguridad y Code Reviewer» — verificable solo si se define el soporte documental.
  - CA-10 (l. 291): «La documentación está completa» — sin checklist.
- Impacto: la DoD (§22, punto 3, l. 359) exige «criterios [...] verificables»; la afirmación de la spec es falsa tal como está escrita y debe corregirse o sustituirse por criterios con evidencia concreta.
- SUPUESTO: el Spec Writer usó «verificable» en sentido de «comprobable en Fase 4», no en sentido de «objetivamente medible hoy». Debe aclararse por escrito.

### H-03 — ALTO — Reducción de alcance multiplataforma presentada como requisito confirmado

- OBSERVADO, BRIEF §1 (l. 4): «Multiplataforma macOS/Linux/Windows mientras las dependencias lo permitan.»
- OBSERVADO, §6.1 (l. 69 y l. 77): bloque etiquetado «(REQUISITO CONFIRMADO)» que incluye «Compatibilidad macOS / Linux / Windows sujeta a las dependencias (alcance de la primera entrega pendiente de decisión del CO).»
- OBSERVADO, decisión 2 (l. 373): «Propuesta recomendada: entregar primero la plataforma de ejecución actual (macOS) con el núcleo portable y dejar Linux/Windows para una entrega inmediata posterior».
- Impacto: el BRIEF **no** condiciona la primera entrega ni prioriza macOS. La spec convierte una propuesta de reducción de alcance en un estado «pendiente de decisión» dentro de un bloque confirmado. Es el hallazgo con mayor potencial de cambio de alcance.
- SUPUESTO: la intención es responsable (evitar comprometer puertos no verificados), pero debe figurar únicamente como PROPUESTA SUJETA A VALIDACIÓN del CO, no como requisito confirmado.

### H-04 — MEDIO — Entregable 4 no se cierra: no hay selección justificada de bibliotecas

- OBSERVADO, BRIEF §12.4 (l. 78): «Selección justificada de bibliotecas» como entregable exigido al cierre de Fase 1.
- OBSERVADO, §11 (l. 179): «El lenguaje y las bibliotecas concreticas se elegirán tras verificación en entorno virtual; en esta fase no se declara ninguna como verificada.»
- OBSERVADO, decisión 4 (l. 375): «Confirmar qué biblioteca criptográfica se adopta una vez verificada en entorno virtual.»
- Impacto: la Fase 1 cierra con candidatas y criterios de verificación, no con una selección. Es defendible por la gobernanza (BRIEF §11 prohíbe instalar sin autorización), pero el entregable queda PARCIAL y debe declararse como tal ante el CO.
- SUPUESTO: el CO aceptará que la «selección justificada» se produzca en Fase 2; no está escrito.

### H-05 — MEDIO — Riesgo de puertos etiquetado como confirmado sin evidencia y fuera del producto

- OBSERVADO, §16 (l. 263): «Riesgo: publicación de puertos del departamento en 0.0.0.0 (n8n 5678, BRAIN 8001, Ollama 11434) → mitigación propuesta: limitar a 127.0.0.1; decisión pendiente del CO», marcado «[REQUISITO CONFIRMADO]».
- OBSERVADO, BRIEF §15 (l. 93): solo registra los servicios «en ejecución» y «health checks HTTP 200»; **no** menciona el binding `0.0.0.0`.
- OBSERVADO, §13 (l. 206): «[SUPUESTO] La infraestructura del departamento [...] no forma parte del producto BLACKVAULT».
- Impacto: se afirma como confirmado un dato que no consta en la fuente autoritativa y se introduce una decisión (la 7) ajena al alcance del producto. Riesgo de inconsistencia entre la spec y el PM/CTO.
- SUPUESTO: el detector de puertos pudo observar el binding en el entorno; debe adjuntarse la evidencia o rebajarse la etiqueta a SUPUESTO.

### H-06 — MEDIO — Advertencias obligatorias sin criterio de aceptación ni prueba

- OBSERVADO, RF-08 (l. 111): «El sistema debe mostrar una advertencia antes de iniciar el cifrado.»
- OBSERVADO, RF-17 (l. 120): «El sistema debe advertir sobre la exposición que supone mostrar una clave en pantalla [...]».
- OBSERVADO, §18: CA-01 a CA-11 no incluyen ningún criterio de advertencia; §19 (pruebas 1-13) tampoco.
- Impacto: dos requisitos confirmados del BRIEF (§6 y §8) quedan sin verificación de aceptación, aunque aparezcan en §14 como «REQUISITO CONFIRMADO».
- SUPUESTO: podrían considerarse cubiertos por CA-02 («mensajes de éxito, advertencia y error»), pero CA-02 verifica presencia visual, no disparo en el momento correcto.

### H-07 — MEDIO — Versionado del formato sin criterio ni prueba

- OBSERVADO, RF-19 (l. 122): «El sistema debe versionar el formato del archivo cifrado.»
- OBSERVADO, §15.1 (l. 233): «Considerar además: [...] manipulación de la cabecera de versión» — sin control ni caso de prueba asociado.
- Impacto: requisito confirmado del BRIEF §5 sin CA propio ni prueba de aceptación; no se puede verificar que un archivo de versión no soportada sea rechazado de forma segura.
- SUPUESTO: la comparación de hash (prueba 3) no cubre versionado.

### H-08 — MEDIO — Nonce único y aleatorio sin verificación explícita

- OBSERVADO, RF-02 (l. 105): «El sistema debe generar un nonce único y aleatorio en cada operación de cifrado.»
- OBSERVADO, §19 (l. 299-311): las 13 pruebas no incluyen comprobación de unicidad de nonce; §15.1 (l. 233) solo dice «considerar [...] reutilización de nonce».
- Impacto: requisito criptográfico explícito del BRIEF §5 sin evidencia de QA definida.
- SUPUESTO: el Code Reviewer podría cubrirlo por inspección, pero la spec no lo asigna a ningún rol ni prueba.

### H-09 — MEDIO — «Permisos restrictivos» y metadatos «completos» sin definición verificable

- OBSERVADO, RF-16 (l. 119): «El sistema debe aplicar permisos restrictivos a los archivos de clave.»
- OBSERVADO, CA-04 (l. 285): «[...] con permisos restrictivos y metadatos completos.»
- OBSERVADO, §12 (l. 197) y §15.2 (l. 245): «La ubicación por defecto del almacén es decisión pendiente del CO» / «definir tras decisión del CO».
- Impacto: no hay modo de decidir si CA-04 pasa sin definir, por sistema operativo, qué permisos son aceptables ni qué conjunto de metadatos es obligatorio (RF-14 enumera cuatro, pero CA-04 dice «completos»).
- SUPUESTO: la intención es «solo el usuario propietario», no está escrito.

### H-10 — MEDIO — Prueba 8 (archivos vacíos) sin comportamiento esperado

- OBSERVADO, §19 prueba 8 (l. 306): «Archivos vacíos: comportamiento definido y documentado.»
- Impacto: el criterio de la prueba es que el comportamiento esté definido, pero la spec no lo define. No existe un resultado esperado (¿cifrar un ciphertext vacío?, ¿rechazar con error?, ¿mensaje específico?). No verificable.
- SUPUESTO: debe resolverse antes de la ejecución de la batería, junto con la decisión 5.

### H-11 — MEDIO — Argon2id: alcance de v1 no resuelto y opción 09 lo ofrece implícitamente

- OBSERVADO, RF-18 (l. 121): «[...] utilizando Argon2id o una alternativa robusta aprobada por arquitectura (habilitación en v1 pendiente de decisión del CO).»
- OBSERVADO, §7 [09] (l. 98): «ajustes de seguridad de la herramienta (por ejemplo, modalidad de derivación desde contraseña y ubicación del almacén de claves, sujetos a decisión pendiente del CO).»
- OBSERVADO, decisión 3 (l. 374): «Propuesta recomendada: no habilitarla en v1».
- Impacto: el menú ofrece configurar derivación por contraseña mientras la recomendación es no habilitarla. Mientras la decisión 3 esté abierta, CA-01 («menú 00-09 operativo») no define si la opción 09 debe exponer esa modalidad.
- SUPUESTO: la salvedad «sujeto a decisión pendiente» evita la contradicción formal, pero deja el comportamiento de la opción 09 indeterminado para QA.

### H-12 — BAJO — Exclusiones añadidas sin respaldo en el BRIEF

- OBSERVADO, §6.2 (l. 86): «[SUPUESTO] Cifrado de directorios completos, multiples archivos en lote, nube, control de acceso por usuarios y recuperación sin clave quedan fuera del alcance de la primera entrega».
- Impacto: ninguno de esos elementos aparece en el BRIEF, por lo que no son carencias; pero son decisiones de alcance nuevas que, si se tratan como confirmadas en Fase 2, generarán ambigüedad. Deben permanecer explícitamente como SUPUESTO y confirmarse en `DECISIONS.md`.
- SUPUESTO: la exclusión es razonable; el riesgo es solo de trazabilidad.

### H-13 — BAJO — Banner ASCII del CO no reproducido en la spec

- OBSERVADO, BRIEF §3 (l. 20-28): bloque ASCII literal con «BLACKVAULT SECURITY TOOL / FILE ENCRYPTION SYSTEM».
- OBSERVADO, §14 (l. 210): «Banner ASCII profesional con el nombre BLACKVAULT y tipografía ASCII estilizada, según el ejemplo conceptual entregado por el CO (BRIEF §3).»
- Impacto: la referencia indirecta es válida porque el BRIEF es fuente autoritativa, pero CA-02 («cumple la identidad visual definida») depende de consultar otro documento. Riesgo bajo de divergencia.
- SUPUESTO: no se requiere reproducir el arte en la spec; se señala para reforzar la trazabilidad.

---

## 4. Ambigüedades y contradicciones que pueden cambiar el alcance

1. **Primera entrega multiplataforma (H-03).** BRIEF §1 exige macOS/Linux/Windows «mientras las dependencias lo permitan»; §6.1 y decisión 2 introducen «macOS primero». Es el único cambio de alcance con efecto directo sobre CA-01 y la prueba 13. Debe ser aprobado por el CO o retirado.
2. **Formato por bloques (H-01).** BRIEF §10 exige un formato autenticado «definido y sometido a revisión criptográfica»; la spec lo deja para la decisión 5 mientras CA-07 y la prueba 9 ya lo dan por existente. Mientras no se resuelva, no se puede estimar ni verificar.
3. **Argon2id en v1 (H-11).** Modalidad opcional según BRIEF §5; recomendación de no incluirla en v1 según decisión 3; opción 09 del menú la menciona como ajuste. Tres estados distintos para un mismo alcance.
4. **Selección de bibliotecas (H-04).** «Selección justificada» (BRIEF §12.4) frente a «candidatas a verificar en Fase 2» (§11). El entregable 4 está abierto.
5. **Ubicación de claves y ruta del proyecto (H-09).** Decisiones 1 y 6 abiertas; RNF-11 exige respetar «el directorio autorizado» sin haberlo fijado. Afecta a CA-04 y CA-11.
6. **Infraestructura departamental (H-05).** Decisión 7 (puertos a localhost) se mezcla con un producto que, según §13, no incluye esa infraestructura. Contradicción interna de alcance, no del BRIEF.
7. **Etiquetado de hallazgos como confirmados (H-05, H-03).** Dos enunciados sin respaldo literal en el BRIEF figuran como REQUISITO CONFIRMADO. La convención de etiquetas de la spec (§14, l. 14-20) pierde fiabilidad si no se corrigen.

---

## 5. Criterios de aceptación no verificables o faltantes

### No verificables tal como están redactados

| Criterio | Problema | Hallazgo |
|---|---|---|
| CA-02 — identidad visual | «animaciones discretas», «estética limpia, moderna y profesional» sin umbral observable | H-02 |
| CA-04 — claves | «permisos restrictivos» y «metadatos completos» sin definición ni SO de referencia | H-09 |
| CA-07 — archivos grandes | depende del formato de la decisión 5, aún no definido | H-01 |
| CA-08 — 13 pruebas | depende de decisiones 2 y 5 y de la verificación de tecnologías (§11) | H-01, H-04 |
| CA-09 — aprobaciones | «documentada» sin soporte documental especificado | H-02 |
| CA-10 — documentación | «completa» sin checklist ni lista de contenidos mínimos | H-02 |
| Prueba 8 (§19) | «comportamiento definido y documentado» sin comportamiento definido | H-10 |

### Criterios o pruebas que faltan frente al BRIEF

| Requisito del BRIEF sin CA/prueba propia | Hallazgo |
|---|---|
| Advertencia antes de cifrar (BRIEF §6) y al mostrar clave (BRIEF §8) | H-06 |
| Versionado del formato cifrado (BRIEF §5) | H-07 |
| Nonce único y aleatorio por operación (BRIEF §5) | H-08 |
| Rechazo de archivos de versión no soportada (dimensión no explícita de BRIEF §5) | H-07 |
| Definición objetiva de permisos de clave por SO (BRIEF §8) | H-09 |

### Observación sobre la afirmación de alineación

La spec dice en §18 (l. 280) que los criterios «están alineados con las 13 pruebas obligatorias», pero no presenta una matriz CA ↔ prueba. Añadir esa matriz (11 CA × 13 pruebas) permitiría comprobar la alineación que se afirma, en particular para CA-02, CA-04, CA-07 y CA-10.

---

## 6. Recomendación ejecutiva para el PM

1. **No elevar aún la spec a aprobada.** Mantener F1-05 bloqueada; la revisión del CTO y la consolidación del PM pueden continuar en paralelo sin esperar los ajustes.
2. **Resolver con el CO, antes de Fase 3, tres decisiones con impacto en alcance:** multiplataforma de la primera entrega (decisión 2), formato autenticado por bloques (decisión 5) y Argon2id en v1 (decisión 3). Las dos primeras condicionan CA-01, CA-07, CA-08 y las pruebas 9 y 13.
3. **Corregir la afirmación de §18**: sustituir «todos los criterios son verificables» por una declaración condicionada a esas decisiones, y añadir la matriz CA ↔ prueba 1-13.
4. **Convertir en criterios medibles** CA-02 (checklist visual), CA-04 (permisos concretos por SO + metadatos obligatorios), CA-09 (documentos de aprobación esperados) y CA-10 (contenidos mínimos del README); definir el resultado esperado de la prueba 8.
5. **Añadir cuatro verificaciones de aceptación** sin ampliar el alcance: advertencias (RF-08/RF-17), versionado (RF-19), unicidad de nonce (RF-02) y rechazo de versión no soportada.
6. **Reetiquetar H-03 y H-05** como PROPUESTA/SUPUESTO, o aportar la evidencia que las sustente; retirar la decisión 7 del alcance del producto y gestionarla como riesgo de infraestructura del departamento.
7. **Declarar el entregable 4 como PARCIAL** en el cierre de Fase 1, con la verificación de bibliotecas (§11) como tarea explícita de Fase 2 y responsable designado.

Con esos ajustes la spec quedaría **ALINEADA** sin necesidad de reestructurar sus 22 secciones.
