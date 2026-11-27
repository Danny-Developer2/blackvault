# BLACKVAULT — Plan de ejecución del Project Manager (cierre de Fase 1)

- Responsable: Project Manager, Departamento de Ingeniería (Hermes).
- Fecha: 2026-11-27.
- naturaleza del documento: consolidación de la especificación, las revisiones del BA y del CTO y el estado del proyecto. Solo documentación: no se ha programado, instalado ni ejecutado prueba alguna para producir este plan.
- Alcance: plan de ejecución propuesto para las fases posteriores a Fase 1. **Todo lo propuesto es PROPUESTA del PM sujeta a aprobación del CO.**

> **Advertencia de gobernanza.** Ningún contenido de este documento constituye aprobación de alcance, autorización de código, declaración de tecnología verificada ni afirmación de prueba ejecutada. Ninguna decisión del CO se presenta como tomada.

---

## 1. Estado de Fase 1 y verificaciones realizadas

Nota histórica: este documento se redactó al cierre de Fase 1. La descripción «en curso» de esa fase corresponde a ese momento; el estado VIGIENTE está en `PROJECT_STATUS.md` y en `docs/reports/PROJECT-CONTROL-VERIFICATION.md`.

Estado general: **FASE 1 (Especificación) en curso, lista para consolidación**. El entregable del PM (F1-04) se cierra con este documento; la puerta de aprobación del CO permanece sin resolver.

Verificaciones realizadas por el PM para este plan:

| Verificación | Resultado comprobado | Fuente |
|---|---|---|
| Especificación de 22 secciones en disco | Confirmado: el archivo `docs/spec/BLACKVAULT-SPEC.md` contiene 22 secciones numeradas (`## 1.` a `## 22.`), comprobadas por recuento sobre el archivo en disco. | `docs/spec/BLACKVAULT-SPEC.md` |
| Revisión del Business Analyst | Confirmado: `docs/reviews/BA-REVIEW.md` emite el veredicto **REQUIERE AJUSTES** con 13 hallazgos H-01 a H-13. | `docs/reviews/BA-REVIEW.md` |
| Resolución de los 13 hallazgos | Confirmado: los 13 hallazgos figuren resueltos en el anexo final de la spec, con acción realizada y sección de destino. | `docs/spec/BLACKVAULT-SPEC.md`, anexo |
| Revisión del CTO / Software Architect | Confirmado: `docs/reviews/CTO-ARCHITECTURE.md` emite el veredicto **VIABLE CON CONDICIONES**, con cinco condiciones C1 a C5 reflejadas en la spec. | `docs/reviews/CTO-ARCHITECTURE.md` |
| Condiciones C1 a C5 | Ninguna está resuelta: verificación de tecnologías pendiente, formato por bloques bloqueado, Argon2id y multiplataforma pendientes de decisión, gobernanza vigente. | Spec, preámbulo de condiciones |
| Entregable 4 (bibliotecas) | Declarado **PARCIAL** en la spec: se presentan candidatas y criterios, no una selección cerrada. | Spec §11 y §21 |
| Estado de ejecución | No hay código, no hay dependencias instaladas, no hay entornos virtuales creados, no se han ejecutado pruebas. | `BRIEF.md` §15, `PROJECT_STATUS.md`, `BLOCKERS.md` |

**Puerta F1-05: ABIERTA (pendiente de resolución).** El término "ABIERTA" significa aquí "no resuelta": la puerta no está cerrada ni aprobada y, por tanto, **no autoriza escribir ni modificar código**. Se cerrará únicamente con la aprobación explícita del CO. Ninguna tarea de implementación puede iniciarse antes de ese acto. Esta puerta es de gobernanza, no un bloqueo técnico; la documentación de Fase 1 continúa y se cierra con este plan.

Nota de trazabilidad: la spec §20 enumera seis pasos (verificación, diseño e implementación, pruebas, documentación, auditoría y publicación). Este plan consolida esa enumeración en cuatro fases posteriores: la verificación de tecnologías se integra en Fase 2, la batería de pruebas en Fase 4, y la publicación queda condicionada a autorización explícita del CO. No se modifica la spec: se interpreta y ordena su secuencia.

---

## 2. Checklist de los nueve entregables exigidos por el CO

Los estados **ENTREGADO / ENTREGADA** significan únicamente "documento presente y verificado en disco". No significan "aprobado por el CO".

| # | Entregable exigido (BRIEF §12) | Estado | Ruta de archivo | Responsable |
|---|---|---|---|---|
| 1 | Especificación de 22 secciones | **ENTREGADO VERIFICADO** | `docs/spec/BLACKVAULT-SPEC.md` | Spec Writer / Senior Requirements Engineer |
| 2 | Arquitectura propuesta | **ENTREGADA** (revisión del CTO, VIABLE CON CONDICIONES; pendiente de validación) | `docs/reviews/CTO-ARCHITECTURE.md` §2; reflejada en spec §10.1 | CTO / Software Architect |
| 3 | Estructura de directorios | **ENTREGADA** (propuesta del CTO; pendiente de validación) | `docs/reviews/CTO-ARCHITECTURE.md` §3; antecedente en spec §10.2 | CTO / Software Architect |
| 4 | Selección justificada de bibliotecas | **PARCIAL** — verificación real en Fase 2 con entorno virtual, versión fijada, prueba mínima y registro de versión y salida | `docs/spec/BLACKVAULT-SPEC.md` §11 y §21; `docs/reviews/CTO-ARCHITECTURE.md` §4 | Senior Backend Engineer, con revisión del CTO |
| 5 | Modelo de amenazas | **ENTREGADO** (propuesto; validación de Seguridad pendiente) | `docs/spec/BLACKVAULT-SPEC.md` §15.1; `docs/reviews/CTO-ARCHITECTURE.md` §5 | CTO / Software Architect, con revisión de Seguridad |
| 6 | Estrategia de gestión de claves | **ENTREGADA** (propuesta; validación pendiente) | `docs/spec/BLACKVAULT-SPEC.md` §15.2; `docs/reviews/CTO-ARCHITECTURE.md` §7 | CTO / Software Architect, con revisión del PM |
| 7 | Plan de pruebas | **ENTREGADO en spec §19** (13 casos más verificaciones adicionales; plan, no ejecución) | `docs/spec/BLACKVAULT-SPEC.md` §19 y §19.1 | Spec Writer, con revisión del PM; ejecución por QA en Fase 4 |
| 8 | Riesgos identificados | **ENTREGADOS** (identificación inicial; evaluación pendiente de validación) | `docs/spec/BLACKVAULT-SPEC.md` §16; `docs/reviews/CTO-ARCHITECTURE.md` §8; matriz de la sección 6 de este plan | PM, con revisión del CTO |
| 9 | Estimación de fases y entregables | **ESTE DOCUMENTO** (sección 4) | `docs/plan/PM-EXECUTION-PLAN.md` | Project Manager |

Conclusión del checklist: ocho entregables tienen documento verificable en disco; el entregable 4 queda parcial por imperativo de gobernanza (BRIEF §11 prohíbe instalar dependencias sin autorización). El cierre definitivo de los nueve está supeditado a la aprobación del CO.

---

## 3. Plan de fases posteriores

**Regla departamental de concurrencia (propuesta del PM):** máximo uno o dos especialistas trabajando en paralelo; el orden por defecto es secuencial. QA, Seguridad y Code Reviewer actúan en modo de lectura sobre el código del producto: producen registros de evidencia y dictámenes, no corrigen su propio hallazgo ni modifican el código; las correcciones las ejecuta el Senior Backend Engineer y se asignan como tarea nueva. Ningún revisor aprueba su propio trabajo.

### 3.1 Fase 2 — Diseño

- **Objetivo:** verificar las tecnologías candidatas en entorno virtual, cerrar el entregable 4, fijar las decisiones del CO que condicionan el diseño, definir los contratos internos y someter el formato criptográfico a revisión, todo antes de escribir código de producto.
- **Especialistas asignados:** Senior Backend Engineer (verificación y diseño); CTO / Software Architect (diseño y revisión). Participaciones puntuales y secuenciales de Seguridad (formato) y PM (decisiones). Nunca más de dos en paralelo.
- **Entradas:** `BRIEF.md`; spec de 22 secciones; `BA-REVIEW.md`; `CTO-ARCHITECTURE.md`; `DECISIONS.md`; decisiones del CO que se soliciten en esta fase.
- **Salidas:** registro de verificación de cada candidata con versión real, comando, salida y sistema operativo; selección justificada de bibliotecas cerrada; diseño detallado de capas e interfaces; formato de archivo revisado o explícitamente bloqueado; registro de decisiones actualizado por el orquestador.

Tareas numeradas:

| ID | Tarea | Responsable |
|---|---|---|
| F2-1 | Solicitar al CO las decisiones 1, 2, 4 y 6, y la 5 si afecta al diseño, antes de cualquier instalación. | PM |
| F2-2 | Confirmar la ruta definitiva aprobada y crear el entorno virtual; fijar versión concreta de Python y del resto de dependencias. | Senior Backend Engineer |
| F2-3 | Verificar `cryptography` (AESGCM) y `PyNaCl` con ida y vuelta AES-256-GCM, nonce aleatorio y fallo de autenticación forzado; registrar versión, comando, salida y sistema operativo. | Senior Backend Engineer |
| F2-4 | Verificar Argon2id solo si el CO habilita la decisión 3; en caso contrario documentar la modalidad como "no disponible en v1" en la opción 09. | Senior Backend Engineer |
| F2-5 | Diseñar y someter a revisión criptográfica el formato autenticado para archivos grandes (decisión 5, condición C2); `core/streaming.py` sigue siendo espacio reservado. | CTO y Seguridad |
| F2-6 | Verificar el empaquetado mínimo según la matriz de sistemas operativos aprobada (decisión 2); si un sistema no está disponible, declarar la limitación. | Senior Backend Engineer |
| F2-7 | Cerrar el entregable 4 con la selección justificada basada en evidencia real; solicitar al orquestador el registro de decisiones. | Senior Backend Engineer y PM |
| F2-8 | Revisar el diseño detallado y la estructura de directorios definitiva; emitir observaciones citadas. | CTO |

- **Dependencias:** aprobación explícita del CO en F1-05 para cualquier instalación; decisiones CO 1, 2, 4 y 6; decisión 5 para el diseño del formato. Sin código de producto.
- **Criterios de cierre de Fase 2:** entregable 4 cerrado con evidencia real; ninguna tecnología declarada verificada sin versión y salida registradas; formato revisado por CTO y Seguridad o declarado bloqueado por escrito; diseño revisado por el CTO; sin secretos en los registros; puerta F1-05 respetada.

### 3.2 Fase 3 — Implementación

- **Objetivo:** implementar la arquitectura aprobada con núcleo criptográfico aislado, gestión segura de claves, escritura segura de archivos y CLI sin operaciones criptográficas directas.
- **Especialistas asignados:** Senior Backend Engineer (implementación); CTO / Software Architect (revisión de diseño); Code Reviewer (verificación estática, solo lectura). Secuencial por defecto; como máximo dos en paralelo.
- **Entradas:** diseño cerrado de Fase 2; entregable 4 cerrado; decisiones CO 3 y 5 resueltas; ruta del proyecto y ubicación del almacén definidas.
- **Salidas:** paquete `src/blackvault/` con las capas acordadas; pruebas unitarias y de integración; registro estático de que `cli/` no importa bibliotecas criptográficas ni `core/`.

Tareas numeradas:

| ID | Tarea | Responsable |
|---|---|---|
| F3-1 | Crear la estructura de paquetes, los contratos de interfaz y el punto de entrada `__main__.py`. | Senior Backend Engineer |
| F3-2 | Implementar `core/`: AES-256-GCM, nonce aleatorio por operación y KDF opcional solo si el CO habilitó Argon2id. | Senior Backend Engineer |
| F3-3 | Implementar `keys/`: clave de 256 bits, identificador único, metadatos obligatorios, codificación Base64, almacén y permisos 0600 en Unix o ACL de solo propietario en Windows. | Senior Backend Engineer |
| F3-4 | Implementar `files/`: validación y canonicalización de rutas, preservación del original, control de sobrescritura y escritura temporal con renombrado atómico. | Senior Backend Engineer |
| F3-5 | Implementar `integrity/`: cabecera versionada autenticada como datos adicionales y operación independiente de verificación. | Senior Backend Engineer |
| F3-6 | Implementar `services/`: orquestación de cifrar, descifrar, verificar, generar/importar/exportar clave y consultar información. | Senior Backend Engineer |
| F3-7 | Implementar `cli/`: banner ASCII literal, menú 00-09, comandos adaptadores, indicadores de progreso, mensajes diferenciados y degradación a texto plano sin ANSI. | Senior Backend Engineer |
| F3-8 | Implementar `config/`, `errors/` y `logging/` con lista de campos prohibidos y redacción de secretos. | Senior Backend Engineer |
| F3-9 | Ejecutar pruebas unitarias y de integración sobre núcleo, formato, errores y permisos; registrar la verificación estática de dependencias de `cli/`. | Senior Backend Engineer; verificación estática por Code Reviewer |

- **Dependencias:** cierre de Fase 2; decisiones CO 3 y 5; aprobación F1-05; evidencia de bibliotecas verificadas. El módulo de streaming no se implementa sin revisión criptográfica aprobada.
- **Criterios de cierre de Fase 3:** módulos implementados y revisados por el CTO; ausencia de secretos en logs, reportes y configuración comprobada por inspección; `cli/` sin importaciones criptográficas; ningún esquema propio de bloques implementado; el Code Reviewer emite hallazgos sin corregirlos ni aprobar su propio trabajo.

### 3.3 Fase 4 — Auditoría independiente

- **Objetivo:** ejecutar con evidencia la batería de 13 pruebas y las verificaciones adicionales, obtener los dictámenes de QA, Seguridad y Code Reviewer y realizar la auditoría independiente.
- **Especialistas asignados:** QA (ejecución y evidencia); Seguridad (revisión criptográfica); Code Reviewer (verificación estática); Auditor independiente; supervisión del CTO y del PM. Máximo dos en paralelo; lectura sobre el código del producto.
- **Entradas:** producto de Fase 3; entorno verificado de Fase 2; decisiones CO 2, 3, 4 y 5 cerradas; plan de pruebas de la spec §19.
- **Salidas:** evidencia por caso y sistema operativo; tres documentos de aprobación; informe de auditoría independiente; registro de no conformidades asignadas al Senior Backend Engineer.

Tareas numeradas:

| ID | Tarea | Responsable |
|---|---|---|
| F4-1 | Preparar fixtures sintéticos, sin claves reales, y el directorio `tests/evidence/<SO>/<caso>/`. | QA |
| F4-2 | Ejecutar las pruebas 1 a 8 y 10 a 13; ejecutar la prueba 9 solo si la decisión 5 está cerrada y la revisión criptográfica documentada. | QA |
| F4-3 | Ejecutar las verificaciones adicionales CA-12 a CA-15 con el mismo estándar de evidencia. | QA y Code Reviewer |
| F4-4 | Compilar por caso comando ejecutado, entrada, salida observada, código de salida, hash cuando corresponda, sistema operativo y versión real de dependencias. | QA |
| F4-5 | Emitir los tres documentos de aprobación con revisor, fecha, alcance, observaciones citadas y dictamen explícito. | QA, Seguridad y Code Reviewer |
| F4-6 | Realizar la auditoría independiente de controles criptográficos y de gobernanza. | Auditor independiente |
| F4-7 | Registrar no conformidades y asignar su corrección al Senior Backend Engineer; el revisor no corrige su propio hallazgo. | PM |

- **Dependencias:** cierre de Fase 3; condición C1 resuelta; decisiones CO 2, 3, 4 y 5 resueltas.
- **Criterios de cierre de Fase 4:** los 13 casos disponen de evidencia registrada o de limitación declarada por sistema no disponible; aprobaciones documentadas de QA, Seguridad y Code Reviewer; informe de auditoría independiente; ninguna afirmación de resultado no ejecutado.

### 3.4 Fase 5 — Documentación y entrega

- **Objetivo:** completar el README, verificar la ejecución desde entorno limpio, consolidar el paquete de entrega y solicitar autorización para cualquier publicación.
- **Especialistas asignados:** Senior Backend Engineer (documentación técnica); QA (verificación en entorno limpio); PM (consolidación); CTO (revisión final). Máximo dos en paralelo.
- **Entradas:** Fase 4 cerrada; aprobaciones documentadas; evidencia consolidada.
- **Salidas:** README con los contenidos mínimos de CA-10; registro de ejecución en entorno limpio; paquete de entrega; solicitud de autorización de publicación o despliegue.
- **Tareas numeradas:**

| ID | Tarea | Responsable |
|---|---|---|
| F5-1 | Redactar el README con los nueve contenidos mínimos exigidos por CA-10. | Senior Backend Engineer |
| F5-2 | Verificar la ejecución desde un entorno limpio siguiendo únicamente el README. | QA |
| F5-3 | Consolidar evidencia, dictámenes e informe de auditoría en el paquete de entrega. | PM |
| F5-4 | Revisar la trazabilidad final entre requisitos, criterios de aceptación y evidencia. | CTO y PM |
| F5-5 | Solicitar autorización explícita del CO para cualquier publicación o despliegue; no ejecutarla mientras no se reciba. | PM |

- **Dependencias:** cierre de Fase 4 y aprobaciones documentadas.
- **Criterios de cierre de Fase 5:** un entorno limpio ejecuta la batería sin consultar otras fuentes; documentación completa; paquete de entrega trazable; ausencia de publicación o despliegue no autorizados.

---

## 4. Estimación de complejidad y esfuerzo

> **ESTIMACIÓN NO VERIFICADA.** Las cifras siguientes son una proposición del PM basada en juicio técnico sobre la documentación disponible. No hay medición real del esfuerzo, no hay datos históricos del equipo y no hay tecnología verificada que sustente los rangos. No deben presentarse al CO como cifras confirmadas ni utilizarse como compromiso sin su aprobación.

Supuestos explícitos:

1. Complejidad global media-alta, coherente con la spec §21 y el veredicto del CTO: incertidumbre concentrada en la verificación de bibliotecas, el formato autenticado para archivos grandes y las pruebas multiplataforma.
2. Equipo reducido con un máximo de dos especialistas en paralelo y secuencialidad por defecto; un solo Senior Backend Engineer ejecuta la implementación.
3. Jornada de referencia de 8 horas; los días-hombre son conversión del rango de horas y no representan calendario.
4. La Fase 2 asume que el CO resuelve las decisiones 1, 2, 4 y 6 antes de la instalación; si se retrasa, la fase se detiene sin consumir el esfuerzo estimado.
5. La Fase 3 asume Argon2id no habilitado en v1 y streaming bloqueado hasta revisión; habilitar cualquiera de los dos incrementa el rango.
6. La Fase 4 asume una sola plataforma verificada; cada sistema operativo adicional añade esfuerzo de ejecución y evidencia.
7. No se incluye integración continua, publicación ni despliegue: requieren autorización explícita del CO.
8. No se incluye tiempo de espera del CO ni reprocesos derivados de más de tres ciclos de revisión.

Desglose por fase y especialista:

| Fase | Especialista | Horas estimadas | Días-hombre |
|---|---|---|---|
| Fase 2 — Diseño | Senior Backend Engineer (verificación y diseño) | 24-32 | 3-4 |
| | CTO / Software Architect | 16-20 | 2-2,5 |
| | Seguridad (revisión del formato) | 8-12 | 1-1,5 |
| | PM y Business Analyst (decisiones y revisión) | 6-8 | 0,75-1 |
| | **Subtotal Fase 2** | **54-72** | **7-9** |
| Fase 3 — Implementación | Senior Backend Engineer | 96-128 | 12-16 |
| | CTO / Software Architect (revisiones) | 12-16 | 1,5-2 |
| | Code Reviewer (verificación estática, solo lectura) | 8-12 | 1-1,5 |
| | **Subtotal Fase 3** | **116-156** | **15-20** |
| Fase 4 — Auditoría independiente | QA (batería y evidencia) | 24-32 | 3-4 |
| | Seguridad (revisión criptográfica) | 16-24 | 2-3 |
| | Code Reviewer (verificación estática) | 12-16 | 1,5-2 |
| | Auditor independiente | 24-32 | 3-4 |
| | CTO y PM (supervisión y no conformidades) | 8-12 | 1-1,5 |
| | **Subtotal Fase 4** | **84-116** | **11-15** |
| Fase 5 — Documentación y entrega | Senior Backend Engineer (README) | 16-24 | 2-3 |
| | QA (entorno limpio) | 8-12 | 1-1,5 |
| | PM (consolidación) | 8-12 | 1-1,5 |
| | CTO (revisión final) | 4-6 | 0,5-0,75 |
| | **Subtotal Fase 5** | **36-54** | **5-7** |

**Estimación total propuesta: 290-398 horas, equivalentes a 36-50 días-hombre** (Fase 1 no se cuantifica: ya está ejecutada y verificada en disco).

Factores que pueden modificar el rango: habilitación de Argon2id en v1 (+8-16 h), formato de streaming con revisión criptográfica extensa (+16-40 h), cobertura simultánea de macOS, Linux y Windows en la prueba 13 (+16-32 h), y cada ciclo adicional de revisión fuera de la regla de tres (+4-8 h por ciclo). Cualquier revisión de esta estimación debe registrarse por el orquestador en `DECISIONS.md`.

---

## 5. Plan de pruebas resumido (plan, no ejecución)

Responsable de la ejecución y de la evidencia: **QA**, en modo de lectura sobre el código del producto, sin corregir sus propios hallazgos. Ninguna de estas pruebas se ha ejecutado en Fase 1.

Regla común de evidencia, aplicable a los 13 casos y a las verificaciones adicionales: cada caso debe registrar **comando ejecutado, entrada, salida observada (stdout y stderr), código de salida, sistema operativo y versión real de las dependencias**, con fecha, ruta del artefacto en `tests/evidence/<SO>/<caso>/` y hash cuando el caso lo requiera. Los datos son sintéticos; nunca se usa una clave real como evidencia publicable. Sin ese registro el caso no se considera aprobado. Requisito previo: condición C1 resuelta y decisiones CO 2, 3, 4 y 5 cerradas.

| # | Prueba obligatoria (BRIEF §13) | Evidencia exigida | Estado propuesto |
|---|---|---|---|
| 1 | Cifrado correcto | Comando y salida; archivo `.enc` generado con cabecera parseable. | Planificada, sin ejecutar |
| 2 | Descifrado correcto | Comando y salida; archivo recuperado escrito en directorio temporal. | Planificada, sin ejecutar |
| 3 | Comparación de hash original vs recuperado | Ambos hashes SHA-256 y resultado de la comparación (CA-03). | Planificada, sin ejecutar |
| 4 | Rechazo de clave incorrecta | Salida de error genérico; comprobación de ausencia de archivo de salida; código de salida. | Planificada, sin ejecutar |
| 5 | Detección de manipulación | Registro del byte modificado en cuerpo y en cabecera, por separado; rechazo sin salida. | Planificada, sin ejecutar |
| 6 | Detección de truncado | Registro de las posiciones de corte, incluido el cierre final; rechazo sin salida parcial. | Planificada, sin ejecutar |
| 7 | Rutas inexistentes | Comando; error controlado; sin traza inesperada ni archivo creado. | Planificada, sin ejecutar |
| 8 | Archivos vacíos | Comportamiento documentado y aprobado previamente; salida registrada y hash de entrada vacía. | Planificada; comportamiento propuesto pendiente de validación del CTO y Seguridad |
| 9 | Archivos grandes | Fixture sintético sobre el umbral definido; evidencia de formato autenticado aprobado y de salida diferida hasta la verificación completa. | **Bloqueada** por decisión 5 y condición C2 |
| 10 | Protección ante sobrescrituras | Intento sin confirmación (rechazo y original intacto) y con confirmación (comportamiento autorizado), con comandos y salidas. | Planificada, sin ejecutar |
| 11 | Interrupciones | Puntos de interrupción; inspección de temporales y destino; ningún temporal promovido a salida válida. | Planificada, sin ejecutar |
| 12 | No exposición de claves en logs | Clave canaria sintética; comando de búsqueda en logs, reportes y configuración; salida sin coincidencias. | Planificada, sin ejecutar |
| 13 | Pruebas en sistemas operativos soportados | Batería ejecutada en cada sistema incluido en la decisión 2, con versión real por sistema. Si un sistema no está disponible, se declara la limitación y no se afirma cobertura. | Planificada; matriz pendiente de decisión 2 |

Verificaciones adicionales (mismo estándar de evidencia; no son pruebas del BRIEF):

| Verificación | Objeto | Responsable | Estado propuesto |
|---|---|---|---|
| CA-12 | Las advertencias de RF-08 y RF-17 se disparan en el momento correcto: antes de cifrar y al mostrar una clave. Se registra la secuencia observada, no solo la presencia del mensaje. | QA | Planificada, sin ejecutar |
| CA-13 | El formato está versionado: la cabecera incluye la versión y las opciones 06 y 07 la informan sin descifrar contenido. | QA | Planificada, sin ejecutar |
| CA-14 | Un archivo con versión no soportada se rechaza de forma explícita, sin degradación ni entrega de contenido. | QA | Planificada, sin ejecutar |
| CA-15 | Cada operación usa un nonce nuevo, único y aleatorio; evidencia de QA sobre una muestra e inspección del Code Reviewer sobre el generador, con método y resultado de ambas. | QA y Code Reviewer | Planificada, sin ejecutar |

La aprobación de QA exige, además, los documentos de aprobación de Seguridad y Code Reviewer descritos en CA-09, con revisor, fecha, alcance, observaciones citadas y dictamen explícito.

---

## 6. Matriz de riesgos

Probabilidad e impacto se expresan como juicio del PM, no como medición. Responsable es quien propone y hace seguimiento de la mitigación; la ejecución de correcciones corresponde al Senior Backend Engineer, nunca al revisor.

| Riesgo | Probabilidad | Impacto | Mitigación propuesta | Responsable |
|---|---|---|---|---|
| C1 — Bibliotecas no verificadas o cambiadas entre entornos | Alta | Alto | Verificación en Fase 2: entorno virtual, versión fijada, instalación, prueba mínima real y registro de versión, comando, salida y sistema operativo. Entregable 4 permanece parcial hasta entonces. | Senior Backend Engineer, revisión del CTO |
| C2 — Formato de archivos grandes mal diseñado o no autenticado | Alta | Crítico | Bloqueo de `core/streaming.py` hasta revisión criptográfica del CTO y Seguridad; prohibido improvisar AES-GCM por bloques; CA-07 y prueba 9 permanecen bloqueados. | CTO y Seguridad |
| C3 — Argon2id incluido o ausente sin decisión del CO | Media | Medio | Decisión 3 pendiente; no habilitar en v1 por propuesta del PM; la opción 09 muestra la modalidad como no disponible hasta la decisión. | PM y CTO |
| C4 — Multiplataforma no verificada o empaquetado no disponible | Media | Alto | Decisión 2 pendiente; fijar matriz de sistemas con el CO; verificar empaquetado en sistema real; declarar limitación si un sistema no está disponible, sin afirmar cobertura. | CTO y PM |
| C5 — Puerta F1-05 interpretada como autorización o como bloqueo técnico | Media | Crítico | Mantener `BLOCKERS.md` distinguiendo puerta de gobernanza de bloqueo técnico; este plan declara la puerta ABIERTA y no resolutiva; ninguna implementación sin aprobación. | PM y CO |
| Riesgo de infraestructura del departamento: servicios publicados en todas las interfaces (`0.0.0.0`) — n8n 5678, brain-service 8001, ollama 11434 | Verificado | Medio | **Fuera del alcance del producto.** Evidencia real aportada por el orquestador: `docker inspect n8n --format '{{json .HostConfig.PortBindings}}'` devolvió `{"5678/tcp":[{"HostIp":"","HostPort":"5678"}]}` y `docker ps` mostró `0.0.0.0:5678->5678/tcp`, con el mismo patrón para 8001 y 11434; un HostIp vacío corresponde al enlace en todas las interfaces. Recomendación al departamento, no decisión del producto: limitar los enlaces a `127.0.0.1` mientras no se requiera acceso desde la red local. | Orquestador del departamento, ámbito de infraestructura |
| Pérdida de clave sin respaldo | Media | Crítico | Advertencia explícita de irrecuperabilidad, fomento del respaldo Base64 manual y política de respaldo por decisión 6. | CTO y PM |
| Exposición de claves en pantalla, logs, historial o configuración | Media | Crítico | Permisos 0600 en Unix y ACL de solo propietario en Windows; redacción de campos prohibidos en el logger; advertencia al exponer; sin transmisión externa; pruebas 12 y CA-12. | CTO y Seguridad |
| Interrupciones y archivos de salida incompletos | Media | Alto | Escritura en temporal del mismo directorio y renombrado atómico solo tras validar integridad; limpieza de temporales; prueba 11. | Senior Backend Engineer |
| Reutilización de nonce o manipulación de cabecera | Baja | Crítico | Nonce aleatorio nuevo por operación; cabecera autenticada como datos adicionales; unicidad estricta pendiente de revisión en streaming; CA-15. | CTO y Seguridad |
| Cambios de alcance no autorizados | Media | Alto | Registro en `DECISIONS.md` y aprobación explícita del CO; las exclusiones permanecen como supuestos pendientes de confirmación. | PM |
| Aporte insuficiente de especialistas o revisiones sin evidencia citada | Media | Medio | Revisiones de BA, CTO y PM con observaciones citadas antes de la puerta; regla de hasta tres ciclos con escalamiento. | PM |
| No conformidades corregidas por el propio revisor | Baja | Alto | QA, Seguridad y Code Reviewer en solo lectura sobre el código; las correcciones las ejecuta el Senior Backend Engineer y el revisor no aprueba su propio hallazgo. | PM |

---

## 7. Decisiones pendientes del CO y recomendación del PM

Ninguna de estas decisiones está tomada. Las recomendaciones son propuestas del PM sujetas a aprobación del CO. La decisión 7 se conserva numerada para trazabilidad con `DECISIONS.md`, pero no es una decisión del producto.

| # | Decisión pendiente | Recomendación del PM | Bloquea |
|---|---|---|---|
| 1 | Ruta definitiva del proyecto | Adoptar `/Users/ing_juan/Desktop/BlackVault`, que ya es el directorio de trabajo de los documentos de Fase 1. | **Fase 2** (creación del entorno y de la estructura). |
| 2 | Alcance multiplataforma de la primera entrega | Entregar primero la plataforma de ejecución actual (macOS) con núcleo portable y verificar Linux y Windows en una entrega inmediata posterior tras comprobar el empaquetado. El BRIEF no prioriza ninguna plataforma: esto es solo propuesta. | **Fase 2** (empaquetado) y **Fase 4** (prueba 13). |
| 3 | Habilitación de Argon2id en v1 | No habilitarla en v1; mantenerla como modalidad opcional planeada y decidir tras la verificación de la biblioteca. Mientras tanto, la opción 09 informa que no está disponible en v1. | **Fase 3** (`core/kdf.py` y comportamiento de la opción 09). |
| 4 | Biblioteca criptográfica definitiva | Verificar `cryptography` (AESGCM) como primera opción frente a `PyNaCl` mediante entorno virtual, versión fijada, prueba mínima y registro real; adoptar la que pase con evidencia. | **Fase 2** (cierre del entregable 4) y **Fase 3** (`core/`). |
| 5 | Formato autenticado para archivos grandes | Aprobar un esquema con cabecera autenticada como datos adicionales, nonce de unicidad estricta, etiqueta por operación y registro final de cierre, solo tras revisión del CTO y Seguridad; no improvisar AES-GCM por bloques. | **Fase 3** (`core/streaming.py`) y **Fase 4** (CA-07 y prueba 9). |
| 6 | Política de respaldo y ubicación del almacén de claves | Almacén local con permisos 0600 en Unix o ACL de solo propietario en Windows; respaldo manual en Base64 bajo responsabilidad del usuario; sin copias en la nube ni envío a servicios externos; advertencia clara de irrecuperabilidad sin respaldo. | **Fase 3** (`keys/store.py` y opción 09). |
| 7 | Puertos de servicios del departamento | No es una decisión del producto: se recomienda al departamento limitar los enlaces a `127.0.0.1` conforme al riesgo de infraestructura de la sección 6, con evidencia `docker inspect` y `docker ps` ya citada. | **No bloquea Fase 2 ni Fase 3**; se gestiona en infraestructura. |

Bloqueo transversal adicional: la aprobación explícita del CO en F1-05 condiciona el inicio de cualquier instalación y de cualquier código. Las decisiones 1 a 6 son las que, según la recomendación del PM, bloquean total o parcialmente las fases 2 y 3. Las decisiones operativas de Nivel 2 se registran en `DECISIONS.md` con revisión del CTO y del PM, sin volver al CO salvo cambio de alcance o decisión crítica.

---

## 8. Puertas de calidad, criterios de terminación (DoD) y regla de reintentos

**DoD por fase (propuesta del PM):**

| Fase | DoD mínimo |
|---|---|
| Fase 2 | Entregable 4 cerrado con evidencia real; decisiones del CO 1, 2, 4 y 6 registradas; formato revisado o bloqueado por escrito; diseño revisado por el CTO; sin instalaciones globales ni secretos en registros. |
| Fase 3 | Capas implementadas según el diseño aprobado; sin secretos en logs ni configuración; verificación estática de que `cli/` no importa criptografía; streaming ausente o revisado; observaciones del CTO y del Code Reviewer citadas y registradas. |
| Fase 4 | 13 casos con evidencia o limitación declarada; CA-12 a CA-15 verificados; tres documentos de aprobación con revisor, fecha, alcance, observaciones citadas y dictamen; informe de auditoría independiente. |
| Fase 5 | README con los nueve contenidos de CA-10; ejecución desde entorno limpio registrada; paquete de entrega consolidado; sin publicación no autorizada. |

**DoD global del producto:** cumplimiento de la spec §18, superación de las 13 pruebas y verificaciones adicionales con evidencia, aprobación documentada de QA, Seguridad y Code Reviewer, y ejecución desde entorno limpio siguiendo solo el README. Toda afirmación de "hecho" o "probado" sin evidencia verificable invalida la DoD.

**Regla de reintentos (propuesta del PM):**

1. Cada no conformidad se registra con revisor, fecha, alcance, observación citada y dictamen; se asigna al Senior Backend Engineer.
2. Se permiten **hasta tres ciclos** completos de corrección y nueva revisión por hallazgo o lote de hallazgos.
3. Agotados los tres ciclos sin dictamen favorable, se escala al **PM y al CTO** para decidir: aceptación condicionada, cambio de diseño, ampliación de plazo o elevación al CO.
4. El **CO interviene solo para decisiones críticas**: cambio de alcance, aprobación del formato criptográfico, habilitación de Argon2id, matriz multiplataforma o autorización de código, publicación y despliegue.
5. En ningún ciclo el revisor corrige su propio hallazgo ni aprueba su propio trabajo; QA, Seguridad y Code Reviewer permanecen en modo de lectura sobre el código del producto.
6. Los ciclos y sus dictámenes se registran como evidencia; no se afirma que una prueba pasó sin registro.

---

## 9. Regla de gobernanza recordatoria

- La puerta F1-05 permanece ABIERTA y no resuelta: **no se escribirá ni modificará código** sin la aprobación explícita del CO.
- **No se realizará ningún commit, push, publicación ni despliegue** sin autorización explícita del CO. Esta regla incluye repositorios, paquetes, imágenes y cualquier artefacto externo.
- No se publicarán claves, secretos ni archivos sensibles en GitHub; los datos de prueba son sintéticos.
- No se instalarán dependencias globales: solo entornos virtuales, con versión fijada y registro real, y solo después de la autorización aplicable.
- No se realizarán acciones irreversibles, no se modificará el alcance aprobado sin justificación y no se aprobará el propio trabajo.
- No se afirmará que una prueba pasó sin evidencia; la verificación de tecnologías de Fase 2 es requisito previo a cualquier afirmación de viabilidad.
- Gemini se usa únicamente como segunda opinión ante errores persistentes, nunca como sustituto del proceso.
- No se modificará ningún archivo fuera del directorio autorizado del proyecto.
- Los archivos de estado (`DECISIONS.md`, `BLOCKERS.md`, `TASK_BOARD.md`, `PROJECT_STATUS.md`) **los actualiza el orquestador**; este plan solo los lee y no los modifica.
- El registro de este plan y de sus futuras revisiones de estimación corresponde al orquestador en `DECISIONS.md`.

**Cierre:** todo lo contenido en este documento es PROPUESTA del PM sujeta a aprobación del CO. No autoriza código, no declara tecnología verificada, no da por aprobado ningún entregable ni decisión y no afirma resultado de prueba alguno.
