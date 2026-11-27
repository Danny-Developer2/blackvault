# BLACKVAULT — Especificación funcional y técnica (Fase 1)

Estado del documento: propuesta para revisión del Business Analyst, el CTO/Software Architect y el Project Manager. Constituye el entregable 1 exigido por el CO. No aprueba alcance, no autoriza implementación y no sustituye la aprobación explícita del CO previa a escribir código.

Esta versión es una reelaboración del documento original a partir de las observaciones de `docs/reviews/BA-REVIEW.md` (13 hallazgos H-01 a H-13) y de `docs/reviews/CTO-ARCHITECTURE.md` (veredicto VIABLE CON CONDICIONES, condiciones C1 a C5). Se conservan las 22 secciones numeradas y el régimen de etiquetado. No se ha programado, instalado ni creado ningún entorno virtual.

Fuente autoritativa: `docs/spec/BRIEF.md` (requisitos confirmados, gobernanza, 9 entregables, 13 pruebas obligatorias y estado verificado del entorno). Documentos de apoyo coherentes: `DECISIONS.md`, `PROJECT_STATUS.md`, `BLOCKERS.md`, `TASK_BOARD.md`, `docs/reviews/BA-REVIEW.md`, `docs/reviews/CTO-ARCHITECTURE.md`.

## Hallazgo inicial: ya existe / no existe proyecto previo

- [REQUISITO CONFIRMADO — HALLAZGO VERIFICADO, BRIEF §15 y PROJECT_STATUS §7-8] No existía directorio previo de BLACKVAULT en Desktop ni en proyectos-web. Evidencia registrada: «búsqueda realizada con `find` y comprobación de rutas; resultado: ningún directorio encontrado»; BRIEF §15: «No existía directorio previo de BLACKVAULT en Desktop ni proyectos-web (búsqueda con find y comprobación de rutas). No hay código que analizar».
- [REQUISITO CONFIRMADO — HALLAZGO VERIFICADO] No hay código implementado, no se han instalado dependencias ni creado entornos virtuales, y no se han ejecutado pruebas (no hay implementación que probar).
- [REQUISITO CONFIRMADO — ESTADO ACTUAL] Al redactar esta spec, la ruta `/Users/ing_juan/Desktop/BlackVault` existe y contiene documentos de Fase 1 (`docs/spec/`, `docs/reviews/`) y los archivos de gobernanza del proyecto. No contiene código fuente.
- [RECOMENDACIÓN] El trabajo se justifica por una carencia concreta y verificada (inexistencia de producto y de código), no por novedad. No se reutiliza ningún componente previo porque no existe.

## Convenciones de etiquetado

- [REQUISITO CONFIRMADO] Procede directamente del BRIEF o de los documentos de gobernanza; no es negociable en esta fase.
- [SUPUESTO] Se asume para dar coherencia a la spec; no ha sido confirmado por el CO y puede cambiar. Debe registrarse en `DECISIONS.md` antes de tratarse como decisión operativa.
- [RECOMENDACIÓN] Juicio técnico del Spec Writer; requiere validación antes de convertirse en requisito.
- [RECOMENDACIÓN PROPUESTA] Juicio técnico que requiere validación explícita del CTO o de Seguridad antes de adoptarse como comportamiento esperado.
- [PROPUESTA SUJETA A VALIDACIÓN DEL CTO Y DEL PM] Corresponde a los entregables 2-9 del CO; se presenta para revisión, no como aprobado.
- [PROPUESTA SUJETA A VALIDACIÓN DEL CO] Corresponde a una decisión pendiente del CO; no se presenta como aprobada ni como requisito confirmado.
- [PROPUESTA SUJETA A REVISIÓN CRIPTOGRÁFICA] Diseño técnico que debe ser revisado por el CTO y Seguridad antes de cualquier implementación; ningún esquema así etiquetado se da por válido.
- [CANDIDATA A VERIFICAR EN FASE 2] Tecnología no probada en este entorno; no se declara verificada. Requiere crear venv, fijar versión concreta, instalar, ejecutar prueba mínima y registrar versión real y salida antes de cualquier afirmación de viabilidad.
- [PARCIAL] Entregable del CO representado en esta spec pero no cerrado al final de Fase 1; su cierre queda como tarea explícita de Fase 2 con responsable propuesto.

## Condiciones del CTO / Software Architect — veredicto VIABLE CON CONDICIONES

[PROPUESTA SUJETA A VALIDACIÓN DEL PM Y APROBACIÓN DEL CO] El CTO emitió una revisión preliminar con veredicto VIABLE CON CONDICIONES. Las cinco condiciones quedan reflejadas en este documento y ninguna está resuelta:

- C1 — Verificación real de tecnologías (Fase 2): ninguna biblioteca está verificada. Toda candidata requiere entorno virtual, versión fijada, instalación, prueba mínima ejecutada y registro de versión y salida (§11, §17, §20).
- C2 — Formato autenticado para archivos grandes: el diseño por bloques está bloqueado hasta revisión criptográfica; CA-07 y la prueba 9 no pueden darse por superados mientras la decisión 5 siga abierta (§12, §15.1, §18, §19).
- C3 — Argon2id en v1: decisión abierta del CO. La derivación desde contraseña no se habilita por defecto y la opción 09 debe reflejar ese estado (§7, §8, decisión 3).
- C4 — Alcance multiplataforma y empaquetado: decisión abierta del CO. El BRIEF exige macOS, Linux y Windows mientras las dependencias lo permitan; la idea de una primera entrega macOS queda únicamente como propuesta (§1, §6.1, §19, decisión 2).
- C5 — Puerta de gobernanza: F1-05 sigue bloqueada. Ninguna implementación puede iniciarse antes de la aprobación explícita del CO (§20, §22).

---

## 1. Nombre del proyecto

- [REQUISITO CONFIRMADO] **BLACKVAULT** — herramienta profesional de ciberseguridad para cifrar y descifrar archivos, de interfaz exclusivamente de línea de comandos (CLI).
- [REQUISITO CONFIRMADO] Sin GUI, navegador ni aplicación web.
- [REQUISITO CONFIRMADO] Multiplataforma macOS / Linux / Windows mientras las dependencias lo permitan, según BRIEF §1. No se condiciona aquí la primera entrega a ninguna plataforma concreta.
- [PROPUESTA SUJETA A VALIDACIÓN DEL CO] Priorizar macOS en una primera entrega con núcleo portable, y verificar Linux y Windows después, es una propuesta abierta (decisión 2 y condición C4). No forma parte de los requisitos confirmados.

## 2. Resumen ejecutivo

- [REQUISITO CONFIRMADO] BLACKVAULT resuelve la necesidad de proteger archivos mediante cifrado autenticado AES-256-GCM, con generación segura de claves, asociación key-archivo, importación/exportación y respaldo de claves, verificación de integridad y detección de claves incorrectas o archivos manipulados.
- [REQUISITO CONFIRMADO] La herramienta opera 100 % por terminal, con un menú numerado de diez opciones (00-09), cada una implementada en su propio módulo con validaciones propias.
- [REQUISITO CONFIRMADO] Calidad de software profesional: robusta, segura, modular, mantenible, documentada y auditada de forma independiente.
- [REQUISITO CONFIRMADO] Gobernanza: proceso del Departamento de Ingeniería (17 perfiles) aplicado desde Fase 1; puerta de control activa que prohíbe escribir o modificar código sin aprobación explícita del CO (BRIEF §11, DECISIONS.md, BLOCKERS.md).
- [REQUISITO CONFIRMADO] No se publicarán claves, secretos ni archivos sensibles en GitHub; no se realizarán acciones irreversibles sin aprobación; no se modificará el alcance aprobado sin justificación; no se aprobará el propio trabajo; no se afirmará que una prueba pasó sin evidencia; no se desplegará ni publicará sin autorización del CO.
- [REQUISITO CONFIRMADO] Gemini se usa únicamente como segunda opinión ante errores persistentes, nunca como sustituto del proceso.
- [REQUISITO CONFIRMADO] Estado verificado del entorno (2026-11-27, BRIEF §15): Docker Desktop iniciado; servicios del departamento en ejecución — n8n (5678), brain-service (8001), ollama (11434, modelo `llama3.2:3b`) — con health checks HTTP 200; delegación de subagents reparada al cambiar el modelo de enrutamiento de `meituan/longcat-2.5:free` (retirado, HTTP 404) a `tencent/hy4-flash:free`, con prueba mínima de subagent devuelta OK. El binding de puertos de esos servicios se trata en §16 como riesgo de infraestructura del departamento, no como parte del producto.
- [SUPUESTO] El usuario operador de la CLI tiene conocimientos básicos de terminal y de gestión de claves criptográficas.
- [RECOMENDACIÓN] Presentar esta spec al BA, al CTO y al PM; el PM consolida plan, riesgos y estimación; la activación de implementación queda supeditada a F1-05 (aprobación del CO), que continúa bloqueada (condición C5).

## 3. Problema que resuelve

- [REQUISITO CONFIRMADO] Necesidad de proteger la confidencialidad e integridad de archivos individuales frente a acceso no autorizado, manipulación y truncado, sin depender de servicios externos ni de interfaces gráficas.
- [REQUISITO CONFIRMADO] Riesgo de pérdida irreversible de contenido por pérdida de claves sin respaldo; la herramienta debe advertirlo explícitamente.
- [REQUISITO CONFIRMADO] Riesgo de exposición de claves por logs, reportes, configuración, pantalla o historial de terminal.
- [REQUISITO CONFIRMADO] Riesgos operativos sobre archivos: rutas inválidas, archivos grandes, interrupciones durante el cifrado, colisiones de nombres, sobrescritura accidental y archivos de salida incompletos.
- [REQUISITO CONFIRMADO] Ausencia total de implementación previa verificada (véase el hallazgo inicial): no hay solución existente que analizar ni reutilizar.
- [SUPUESTO] El contexto de uso incluye entornos donde instalar software con GUI o enviar archivos a servicios en la nube no es aceptable.

## 4. Objetivo general

- [REQUISITO CONFIRMADO] Construir una herramienta CLI profesional, multiplataforma mientras las dependencias lo permitan, que cifre y descifre archivos con cifrado autenticado, gestione claves de forma segura y valide la integridad antes de entregar cualquier contenido descifrado, cumpliendo los estándares de gobernanza del Departamento de Ingeniería y sometiéndose a auditoría independiente.

## 5. Objetivos específicos

- [REQUISITO CONFIRMADO] Cifrar archivos individuales y descifrar archivos previamente cifrados, conservando el original sin modificarlo ni eliminarlo.
- [REQUISITO CONFIRMADO] Generar claves aleatorias seguras de 256 bits mediante el generador seguro del sistema operativo, guardarlas en archivo independiente y mostrarlas en Base64 para respaldo manual.
- [REQUISITO CONFIRMADO] Asociar claves con sus archivos cifrados mediante un identificador único de clave.
- [REQUISITO CONFIRMADO] Importar y exportar/respaldar claves, permitiendo su recuperación desde respaldo o importación.
- [REQUISITO CONFIRMADO] Validar autenticidad e integridad antes de entregar el archivo descifrado; rechazar claves incorrectas, archivos corruptos, manipulados y truncados.
- [REQUISITO CONFIRMADO] Consultar información de archivos cifrados y de claves (identificador, fecha de creación, algoritmo y versión, entre otros metadatos).
- [REQUISITO CONFIRMADO] Administrar claves de manera segura: permisos restrictivos definidos por sistema operativo, validación de formato, advertencias sobre pérdida o exposición y ningún secreto en logs.
- [REQUISITO CONFIRMADO] Mantener una interfaz de terminal profesional (banner ASCII, menú numerado, colores semánticos, indicadores de progreso y mensajes de éxito/advertencia/error).
- [REQUISITO CONFIRMADO] Alcanzar las 13 pruebas obligatorias con evidencia verificable y la aprobación de QA, Seguridad y Code Reviewer, una vez cerradas las condiciones C1 a C4.

## 6. Alcance funcional

### 6.1 Incluido (REQUISITO CONFIRMADO)

- Operaciones de cifrado y descifrado de archivos individuales.
- Generación, importación, exportación/respaldo y consulta de claves.
- Verificación de integridad y autenticidad de archivos cifrados.
- Consulta de información de archivos cifrados y de claves.
- Configuración de seguridad desde la propia CLI (opción 09), con el comportamiento definido en §7 mientras la decisión 3 permanezca abierta.
- Ejecución íntegramente por terminal, sin GUI ni servicios web.
- Compatibilidad macOS / Linux / Windows mientras las dependencias lo permitan.
- Versionado del formato de archivo cifrado.

### 6.2 Excluido (REQUISITO CONFIRMADO / SUPUESTO)

- [REQUISITO CONFIRMADO] Interfaz gráfica, navegador o aplicación web.
- [REQUISITO CONFIRMADO] Algoritmos criptográficos propios.
- [REQUISITO CONFIRMADO] Transmisión de claves a servicios externos.
- [REQUISITO CONFIRMADO] Eliminación o modificación del archivo original durante el cifrado.
- [SUPUESTO] Cifrado de directorios completos, múltiples archivos en lote, nube, control de acceso por usuarios y recuperación sin clave quedan fuera del alcance de la primera entrega. Estas exclusiones no aparecen en el BRIEF: son aportaciones del Spec Writer, no carencias del producto. Deben registrarse en `DECISIONS.md` para ser confirmadas o retiradas; el orquestador del Departamento realizará ese registro.

## 7. Funcionalidades principales

- [REQUISITO CONFIRMADO] **[01] Encrypt File** — cifrar un archivo individual; valida existencia y accesibilidad, selecciona o genera clave, muestra advertencia antes de iniciar, cifra, guarda con extensión `.enc`, guarda/exporta la clave según decisión del usuario y muestra el resultado. No elimina ni modifica el original; no sobrescribe archivos existentes sin autorización explícita.
- [REQUISITO CONFIRMADO] **[02] Decrypt File** — descifrar un archivo `.enc`; selecciona o importa clave, valida formato e integridad, descifra, guarda el archivo recuperado y verifica la terminación correcta. Si la clave es incorrecta o el archivo fue manipulado, cancela sin generar salida parcialmente descifrada.
- [REQUISITO CONFIRMADO] **[03] Generate Encryption Key** — genera una clave aleatoria segura de 256 bits con el RNG del SO; la guarda en archivo independiente y la muestra en Base64 para respaldo manual.
- [REQUISITO CONFIRMADO] **[04] Import Encryption Key** — importa una clave desde un respaldo, validando su formato.
- [REQUISITO CONFIRMADO] **[05] Export / Backup Key** — exporta y respalda claves, con advertencias sobre exposición y pérdida.
- [REQUISITO CONFIRMADO] **[06] Verify Encrypted File** — verifica la integridad y autenticidad de un archivo cifrado sin entregar contenido descifrado.
- [REQUISITO CONFIRMADO] **[07] File Information** — consulta metadatos del archivo cifrado (por ejemplo, versión de formato, algoritmo, identificador de clave asociado).
- [REQUISITO CONFIRMADO] **[08] Key Information** — consulta metadatos de la clave (identificador único, fecha de creación, algoritmo y versión).
- [REQUISITO CONFIRMADO] **[09] Security Configuration** — opción visible y operativa del menú para los ajustes de seguridad de la herramienta, como la ubicación del almacén de claves. Mientras la decisión 3 del CO siga abierta, la modalidad de derivación por contraseña se muestra en la interfaz como «no disponible en v1 hasta decisión del CO»: no se ofrece como funcionalidad activa ni se puede habilitar desde esta opción. CA-01 exige que la opción 09 exista y responda, no que esa funcionalidad esté habilitada. Si el CO aprueba su inclusión, el comportamiento se actualiza y se registra en `DECISIONS.md`.
- [REQUISITO CONFIRMADO] **[00] Exit** — salida ordenada de la aplicación.
- [REQUISITO CONFIRMADO] Cada opción dispone de su propio módulo y de validaciones específicas.

## 8. Requisitos funcionales

- [RF-01 — REQUISITO CONFIRMADO] El sistema debe cifrar archivos individuales con AES-256-GCM y guardar el resultado con extensión `.enc`.
- [RF-02 — REQUISITO CONFIRMADO] El sistema debe generar un nonce único y aleatorio en cada operación de cifrado. Su verificación se asigna a evidencia de QA y a inspección del Code Reviewer (CA-15 y §19).
- [RF-03 — REQUISITO CONFIRMADO] El sistema debe generar claves de 256 bits con el generador seguro del sistema operativo.
- [RF-04 — REQUISITO CONFIRMADO] El sistema debe guardar la clave en un archivo independiente y mostrarla en Base64 para respaldo manual.
- [RF-05 — REQUISITO CONFIRMADO] El sistema debe permitir recuperar la clave desde un respaldo o importación; si se pierde y no hay respaldo, debe explicar que el contenido no podrá recuperarse.
- [RF-06 — REQUISITO CONFIRMADO] El sistema debe asociar cada clave con sus archivos cifrados mediante un identificador único de clave.
- [RF-07 — REQUISITO CONFIRMADO] El sistema debe validar la existencia y accesibilidad de la ruta antes de cifrar o descifrar.
- [RF-08 — REQUISITO CONFIRMADO] El sistema debe mostrar una advertencia antes de iniciar el cifrado. El criterio de aceptación verifica que se dispara en ese momento y no solo que el mensaje existe (CA-12).
- [RF-09 — REQUISITO CONFIRMADO] El sistema no debe eliminar ni modificar el archivo original durante el cifrado.
- [RF-10 — REQUISITO CONFIRMADO] El sistema no debe sobrescribir archivos existentes sin autorización explícita del usuario.
- [RF-11 — REQUISITO CONFIRMADO] El sistema debe validar el formato y la integridad antes de descifrar y debe verificar la terminación correcta del descifrado.
- [RF-12 — REQUISITO CONFIRMADO] El sistema debe rechazar claves incorrectas, archivos corruptos, manipulados o truncados, cancelando sin generar salida parcialmente descifrada.
- [RF-13 — REQUISITO CONFIRMADO] El sistema debe validar la integridad y autenticidad de un archivo cifrado como operación independiente.
- [RF-14 — REQUISITO CONFIRMADO] El sistema debe registrar para cada clave los metadatos obligatorios: identificador único, fecha de creación, algoritmo y versión. Estos cuatro constituyen el conjunto mínimo exigible por CA-04; cualquier metadato adicional es propuesta sujeta a validación.
- [RF-15 — REQUISITO CONFIRMADO] El sistema debe validar el formato de las claves importadas.
- [RF-16 — REQUISITO CONFIRMADO] El sistema debe aplicar permisos restrictivos a los archivos de clave. Los permisos objetivo quedan definidos como: modo 0600 (solo propietario) en sistemas Unix y ACL que conceda acceso únicamente al propietario en Windows. [SUPUESTO] El mecanismo concreto de Windows se verifica en Fase 2 sobre el sistema operativo real; no se afirma aquí su funcionamiento. La comprobación de permisos forma parte de CA-04.
- [RF-17 — REQUISITO CONFIRMADO] El sistema debe advertir sobre la exposición que supone mostrar una clave en pantalla (personas con acceso a la terminal o a su historial). El criterio de aceptación verifica que la advertencia se emite en el momento de la exposición, no solo que existe (CA-12).
- [RF-18 — REQUISITO CONFIRMADO] El sistema debe soportar derivación de claves desde contraseña únicamente si esa modalidad se habilita, utilizando Argon2id o una alternativa robusta aprobada por arquitectura. La habilitación en v1 depende de la decisión 3 del CO (condición C3); mientras esté abierta, la opción 09 informa que la modalidad no está disponible en v1.
- [RF-19 — REQUISITO CONFIRMADO] El sistema debe versionar el formato del archivo cifrado y rechazar de forma segura las versiones no soportadas, sin degradación silenciosa (CA-13 y CA-14).
- [RF-20 — REQUISITO CONFIRMADO] El sistema debe ofrecer la consulta de información de archivos cifrados y de claves.
- [RF-21 — REQUISITO CONFIRMADO] El sistema debe ofrecer menú numerado con las diez opciones definidas, cada una en su propio módulo.
- [RF-22 — REQUISITO CONFIRMADO] El sistema debe mostrar mensajes diferenciados de éxito, advertencia y error, e indicadores de progreso.
- [RF-23 — RECOMENDACIÓN] Para archivos grandes, el sistema debería procesar por bloques únicamente con un formato autenticado definido y revisado criptográficamente; el diseño está bloqueado por la decisión 5 y la condición C2 (§12 y §15.1).

## 9. Requisitos no funcionales

- [RNF-01 — REQUISITO CONFIRMADO] Seguridad: usar bibliotecas reconocidas y mantenidas; nunca implementar algoritmos propios. Ninguna biblioteca se declara verificada en Fase 1 (condición C1).
- [RNF-02 — REQUISITO CONFIRMADO] No almacenar contraseñas ni claves en logs, reportes ni configuración.
- [RNF-03 — REQUISITO CONFIRMADO] No transmitir claves a servicios externos.
- [RNF-04 — REQUISITO CONFIRMADO] Robustez: detectar y manejar archivos manipulados, claves incorrectas, archivos truncados, rutas inválidas, archivos vacíos y archivos grandes.
- [RNF-05 — REQUISITO CONFIRMADO] Integridad de escritura: escritura segura mediante archivos temporales y renombrado atómico cuando sea posible, para evitar archivos de salida incompletos.
- [RNF-06 — REQUISITO CONFIRMADO] Continuidad ante interrupciones: una interrupción durante el cifrado no debe dejar un archivo de salida que parezca válido.
- [RNF-07 — REQUISITO CONFIRMADO] Multiplataforma: macOS, Linux y Windows mientras las dependencias lo permitan. La matriz concreta de la primera entrega es decisión abierta del CO (decisión 2, condición C4).
- [RNF-08 — REQUISITO CONFIRMADO] Mantenibilidad: arquitectura modular con separación de responsabilidades (BRIEF §9).
- [RNF-09 — REQUISITO CONFIRMADO] Auditabilidad: diseñado para auditoría independiente; toda afirmación de prueba debe respaldarse con evidencia.
- [RNF-10 — REQUISITO CONFIRMADO] Documentación: completa y suficiente para ejecutar desde un entorno limpio siguiendo el README; contenidos mínimos medibles en CA-10.
- [RNF-11 — REQUISITO CONFIRMADO] Gobernanza: respetar las restricciones del BRIEF §11 (directorio autorizado, entorno virtual sin instalaciones globales, sin secretos en GitHub, sin acciones irreversibles sin aprobación, sin publicación sin autorización).
- [RNF-12 — SUPUESTO] La CLI debe iniciar y responder en un tiempo razonable incluso con archivos grandes; el umbral concreto se definirá en Fase 2 con datos reales de rendimiento y se registrará en `DECISIONS.md`.
- [RNF-13 — RECOMENDACIÓN] Los mensajes de error deben ser claros para el operador sin revelar detalles criptográficos explotables.

## 10. Arquitectura técnica propuesta

[PROPUESTA SUJETA A VALIDACIÓN DEL CTO Y DEL PM — entregables 2 y 3 del CO. No aprobada.]

### 10.1 Entregable 2 — Arquitectura propuesta

- [PROPUESTA SUJETA A VALIDACIÓN] Arquitectura modular en capas, con separación mínima obligatoria (BRIEF §9): (a) CLI/interfaz de terminal, (b) core criptográfico, (c) gestión de claves, (d) gestión de archivos, (e) validación e integridad, (f) configuración, (g) manejo de errores, (h) logging seguro, (i) pruebas y (j) documentación. La revisión del CTO propone añadir una capa de servicios entre la CLI y el núcleo como orquestador de casos de uso.
- [REQUISITO CONFIRMADO] La CLI nunca implementa operaciones criptográficas directamente: consume servicios del núcleo. La comprobación se instrumenta como verificación estática y se registra como evidencia (§19).
- [PROPUESTA SUJETA A VALIDACIÓN] Flujo de dependencias unidireccional: la capa CLI depende de los servicios del núcleo; el núcleo no depende de la CLI. La criptografía se aísla en un módulo con interfaz estable para facilitar auditoría y sustitución de biblioteca.
- [PROPUESTA SUJETA A VALIDACIÓN] Escritura segura centralizada: todo archivo de salida se escribe en temporal dentro del mismo directorio y se renombra de forma atómica tras validar integridad; la capa de gestión de archivos posee esta responsabilidad.
- [PROPUESTA SUJETA A VALIDACIÓN] El manejo de errores y el logging seguro son transversales; el logger dispone de una lista de campos prohibidos (claves, contraseñas, material secreto) con un filtro de redacción.
- [PROPUESTA SUJETA A REVISIÓN CRIPTOGRÁFICA] El módulo de procesamiento por bloques queda como espacio reservado, sin funcionalidad, hasta que se apruebe un formato autenticado (condición C2, decisión 5).

### 10.2 Entregable 3 — Estructura de directorios propuesta

- [PROPUESTA SUJETA A VALIDACIÓN] Estructura preliminar, expresada como lista de directorios y sujeta a la revisión del CTO:
  - `BlackVault/`: `README.md`, `DECISIONS.md`, `PROJECT_STATUS.md`, `BLOCKERS.md`, `TASK_BOARD.md`.
  - `docs/spec/`: `BRIEF.md` (fuente autoritativa) y `BLACKVAULT-SPEC.md`.
  - `docs/reviews/`: `BA-REVIEW.md`, `CTO-ARCHITECTURE.md` y, como sugerencia, `SECURITY-REVIEW.md` para la revisión criptográfica.
  - `docs/plan/`: `PM-EXECUTION-PLAN.md`.
  - `src/blackvault/`: paquete importable con `cli/`, `services/`, `core/`, `keys/`, `files/`, `integrity/`, `config/`, `errors/` y `logging/`.
  - `tests/`: `unit/`, `integration/`, `acceptance/`, `fixtures/` y `evidence/`.
  - `scripts/` y `.github/`: solo si el CO autoriza integración continua o publicación.
- [REQUISITO CONFIRMADO] El CTO propone la estructura definitiva antes de implementar.
- [RECOMENDACIÓN] Mantener `docs/spec/` como fuente autoritativa de requisitos y `DECISIONS.md` como registro único de decisiones de Nivel 1 y Nivel 2, incluidas las exclusiones de §6.2 y los supuestos de esta spec.

## 11. Tecnologías recomendadas y justificación

[PROPUESTA SUJETA A VALIDACIÓN DEL CTO Y DEL PM — entregable 4 del CO.]

- [PARCIAL — ENTREGABLE 4 DEL CO] Al cierre de Fase 1 este entregable queda PARCIAL: se presentan candidatas y criterios de verificación, no una selección justificada cerrada. La razón es la gobernanza del BRIEF §11, que prohíbe instalar dependencias sin autorización. No se afirma que ninguna opción sea viable.
- [REQUISITO CONFIRMADO] El lenguaje y las bibliotecas concretas se elegirán tras verificación en entorno virtual; en esta fase no se declara ninguna como verificada (condición C1).
- [TAREA EXPLÍCITA DE FASE 2 — RESPONSABLE PROPUESTO: Senior Backend Engineer, con revisión del CTO] Verificación en venv con versión fijada y prueba mínima: crear entorno virtual, fijar versión concreta en el archivo de dependencias, instalar esa versión, ejecutar una prueba mínima real de ida y vuelta cifrado/descifrado y de fallo de autenticación, y registrar versión instalada, comando, salida y sistema operativo. Solo con esa evidencia se cierra el entregable 4 y se adopta una biblioteca.
- [CANDIDATA A VERIFICAR EN FASE 2] Lenguaje candidato: Python 3 — criterio de verificación: crear entorno virtual, comprobar versión real y ejecutar una prueba mínima de cifrado/descifrado. Justificación propuesta: portabilidad macOS/Linux/Windows y ecosistema cripto maduro. No se instala ni se afirma nada ahora.
- [CANDIDATA A VERIFICAR EN FASE 2] Biblioteca criptográfica candidata A: `cryptography` (AESGCM) — criterio de verificación: crear venv, fijar e instalar versión, ejecutar prueba mínima de cifrado y descifrado autenticados con AES-256-GCM y nonce aleatorio, forzar un fallo de autenticación y registrar versión y ambas salidas.
- [CANDIDATA A VERIFICAR EN FASE 2] Biblioteca criptográfica candidata B: `PyNaCl` — criterio de verificación: crear venv, fijar e instalar versión, ejecutar la misma prueba mínima y comprobar explícitamente si expone AES-256-GCM; registrar versión y salida.
- [CANDIDATA A VERIFICAR EN FASE 2 — CONDICIONADA A LA DECISIÓN 3] Derivación de clave: Argon2id — criterio de verificación: confirmar la API real en la versión fijada y ejecutar una prueba mínima de derivación con parámetros explícitos registrados. No se habilita en v1 salvo decisión del CO.
- [CANDIDATA A VERIFICAR EN FASE 2 — CONDICIONADA A LA DECISIÓN 2] Empaquetado/distribución multiplataforma — criterio de verificación: construir un ejecutable mínimo en cada SO incluido en el alcance aprobado y ejecutarlo desde entorno limpio siguiendo el README.
- [CANDIDATA A VERIFICAR EN FASE 2] Presentación y pruebas: biblioteca de renderizado de terminal y marco de pruebas — criterio común: fijar versión, instalar en venv, ejecutar prueba mínima y registrar versión y salida observable, incluida la degradación a texto plano sin ANSI.
- [REQUISITO CONFIRMADO] Criterio de aceptación de cualquier candidata: crear venv, fijar versión, instalar, ejecutar prueba mínima, registrar versión real y salida. Sin esa evidencia, la tecnología permanece como CANDIDATA A VERIFICAR.
- [RECOMENDACIÓN] No instalar dependencias globales; usar exclusivamente entornos virtuales, conforme al BRIEF §11.

## 12. Modelo de datos preliminar

[PROPUESTA SUJETA A VALIDACIÓN DEL CTO — modelo preliminar, no implementado.]

- [REQUISITO CONFIRMADO] Formato de archivo cifrado versionado, con al menos: versión de formato, algoritmo, nonce único, identificador de clave y datos cifrados con etiqueta de autenticidad GCM.
- [REQUISITO CONFIRMADO] Registro de clave con, como mínimo: identificador único, fecha de creación, algoritmo y versión, y material de clave en archivo independiente codificado en Base64 para respaldo.
- [PROPUESTA SUJETA A REVISIÓN CRIPTOGRÁFICA] Criterio de verificación del formato autenticado para archivos grandes, que condiciona CA-07 y la prueba 9: (a) cabecera con magic de identificación, versión, algoritmo, nonce, identificador de clave y metadatos necesarios; (b) cabecera autenticada como datos adicionales autenticados, de modo que cualquier cambio en versión, nonce o identificador provoque fallo de autenticación; (c) etiqueta de autenticación por operación y un registro final de cierre que vincule cabecera, número de bloques y longitud total, para detectar truncado y reordenamiento; (d) promoción del archivo temporal a salida definitiva solo después de verificar todas las etiquetas y el cierre. Longitudes, orden de campos, construcción concreta, límite de bloque y política de reanudación quedan sujetos a revisión del CTO y Seguridad. Nada de este diseño se da por aprobado ni se implementa antes de esa revisión (decisión 5, condición C2).
- [PROPUESTA SUJETA A REVISIÓN CRIPTOGRÁFICA] Para archivos grandes, el formato por bloques debe definirse y someterse a revisión criptográfica antes de adopción; no se improvisa AES-GCM por bloques (BRIEF §10). Queda prohibido reutilizar la misma pareja clave-nonce en bloques independientes o concatenar etiquetas sin autenticar número, orden y total de bloques.
- [REQUISITO CONFIRMADO] Asociación clave-archivo mediante identificador único de clave presente en la cabecera del archivo cifrado; la clave nunca viaja dentro del archivo cifrado.
- [REQUISITO CONFIRMADO] Rechazo explícito de versiones de formato no soportadas, sin degradación automática a versiones anteriores (CA-14).
- [SUPUESTO] No se requiere base de datos; la persistencia se resuelve con archivos en el almacén de claves. La ubicación por defecto del almacén es decisión pendiente del CO (decisión 6) y debe registrarse en `DECISIONS.md`.

## 13. APIs e integraciones

- [REQUISITO CONFIRMADO] No se requieren APIs externas ni integraciones con servicios de terceros.
- [REQUISITO CONFIRMADO] No se transmiten claves ni secretos a servicios externos.
- [REQUISITO CONFIRMADO] La integración relevante es con el generador seguro de aleatoriedad del sistema operativo para claves y nonces.
- [REQUISITO CONFIRMADO] La interfaz de integración con el usuario es la CLI local; cada opción del menú invoca servicios del núcleo.
- [RECOMENDACIÓN] Definir una interfaz interna estable entre CLI y núcleo para permitir pruebas unitarias sin depender de la terminal.
- [SUPUESTO] La infraestructura del departamento (n8n, brain-service, ollama) no forma parte del producto BLACKVAULT; es soporte del proceso de ingeniería. El binding de puertos verificado en esos servicios se registra en §16 como riesgo de infraestructura del departamento, no como decisión del producto.

## 14. Consideraciones de UX/UI

- [REQUISITO CONFIRMADO] Banner ASCII profesional con el nombre BLACKVAULT y tipografía ASCII estilizada, según el ejemplo conceptual entregado por el CO (BRIEF §3). Se reproduce literalmente a continuación para que CA-02 no dependa de consultar otro documento:

        ██████╗ ██╗      █████╗  ██████╗██╗  ██╗
        ██╔══██╗██║     ██╔══██╗██╔════╝██║ ██╔╝
        ██████╔╝██║     ███████║██║     █████╔╝
        ██╔══██╗██║     ██╔══██║██║     ██╔═██╗
        ██████╔╝███████╗██║  ██║╚██████╗██║  ██╗
        ╚═════╝ ╚══════╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝

                 BLACKVAULT SECURITY TOOL
                     FILE ENCRYPTION SYSTEM

- [REQUISITO CONFIRMADO] Colores: verde, cian, blanco y rojo para advertencias.
- [REQUISITO CONFIRMADO] Panel de información de versión y estado del sistema.
- [REQUISITO CONFIRMADO] Menús numerados con las diez opciones definidas.
- [REQUISITO CONFIRMADO] Indicadores de progreso durante operaciones largas.
- [REQUISITO CONFIRMADO] Mensajes de éxito, advertencia y error claramente diferenciados.
- [REQUISITO CONFIRMADO] Separadores visuales y animaciones discretas; estética limpia, moderna y profesional. A efectos de CA-02, «animaciones discretas» significa transiciones breves que no bloquean la entrada ni alteran el contenido; no se exige una métrica de temporización.
- [REQUISITO CONFIRMADO] Advertencia antes de iniciar el cifrado y advertencia al mostrar una clave en pantalla por riesgo de exposición; el momento de disparo se verifica en CA-12.
- [RECOMENDACIÓN] Confirmación explícita antes de cualquier sobrescritura y mensaje claro de irrecuperabilidad cuando se pierde una clave sin respaldo.
- [SUPUESTO] La terminal soporta ANSI; si no, se degrada a texto plano sin pérdida de información.

## 15. Requisitos de seguridad

### 15.1 Entregable 5 — Modelo de amenazas

[PROPUESTA SUJETA A VALIDACIÓN DEL CTO Y DE SEGURIDAD — no aprobado.]

- [REQUISITO CONFIRMADO] Amenazas reconocidas por el CO (BRIEF §10): archivos manipulados, claves incorrectas, archivos truncados, rutas inválidas, archivos de gran tamaño, interrupciones durante el cifrado, colisiones de nombres, sobrescritura accidental, exposición de claves y archivos de salida incompletos.
- [PROPUESTA SUJETA A VALIDACIÓN] Control para manipulación/truncado: etiqueta de autenticación GCM verificada antes de entregar la salida; cabecera autenticada como datos adicionales; rechazo sin archivo parcial (CA-05 y CA-07).
- [PROPUESTA SUJETA A VALIDACIÓN] Control para clave incorrecta: fallo de autenticación tratado como error genérico de clave incorrecta o archivo manipulado, sin distinguir información explotable.
- [PROPUESTA SUJETA A VALIDACIÓN] Control para colisiones y sobrescritura: comprobación de existencia y autorización explícita; escritura temporal y renombrado atómico.
- [PROPUESTA SUJETA A VALIDACIÓN] Control para exposición: permisos 0600 en Unix y ACL de solo propietario en Windows, sin secretos en logs, advertencia en pantalla, sin transmisión externa.
- [PROPUESTA SUJETA A VALIDACIÓN] Control para interrupciones: el archivo temporal no se promueve a salida final si no se completó y validó la operación.
- [PROPUESTA SUJETA A VALIDACIÓN] Control para versión no soportada: rechazo explícito de la cabecera con versión desconocida, sin degradación silenciosa (CA-14).
- [PROPUESTA SUJETA A VALIDACIÓN] Control para reutilización de nonce: nonce aleatorio nuevo en cada operación; en el formato por bloques, unicidad estricta pendiente de revisión criptográfica y nunca derivada del identificador de clave (CA-15).
- [PROPUESTA SUJETA A VALIDACIÓN] Considerar además: manipulación de la cabecera de versión, compartir clave sin canal seguro y ejecución desde directorios no autorizados.
- [PROPUESTA SUJETA A REVISIÓN CRIPTOGRÁFICA] El procesamiento por bloques permanece bloqueado hasta la revisión del CTO y Seguridad (condición C2). No se implementa ningún esquema propio sin esa revisión.

### 15.2 Entregable 6 — Estrategia de gestión de claves

[PROPUESTA SUJETA A VALIDACIÓN DEL CTO Y DEL PM — no aprobado.]

- [REQUISITO CONFIRMADO] Generación segura con RNG del SO; clave de 256 bits en archivo independiente y Base64 para respaldo manual.
- [REQUISITO CONFIRMADO] Metadatos obligatorios por clave: identificador único, fecha de creación, algoritmo y versión.
- [REQUISITO CONFIRMADO] Permisos objetivo: modo 0600 en sistemas Unix y ACL de solo propietario en Windows, aplicados desde la creación del archivo para evitar una ventana de exposición. Su comprobación se incluye en CA-04 y en las pruebas unitarias.
- [REQUISITO CONFIRMADO] Importación con validación de formato; exportación/respaldo; recuperación desde respaldo o importación.
- [REQUISITO CONFIRMADO] Prohibición de guardar claves en texto plano en logs, reportes ni configuración; prohibición de transmitirlas a servicios externos.
- [REQUISITO CONFIRMADO] Advertencias por pérdida (contenido irrecuperable sin respaldo) y por exposición (pantalla e historial), con verificación de disparo en CA-12.
- [PROPUESTA SUJETA A VALIDACIÓN] Política de retención/respaldo y ubicación por defecto del almacén de claves: definir tras decisión del CO (decisión 6) y registrar en `DECISIONS.md`.

### 15.3 Controles criptográficos confirmados

- [REQUISITO CONFIRMADO] AES-256-GCM como cifrado autenticado; nonce único y aleatorio por operación; RNG del SO; sin algoritmos propios; bibliotecas reconocidas y mantenidas, ninguna verificada en Fase 1.
- [REQUISITO CONFIRMADO] Derivar claves desde contraseñas solo si se habilita la modalidad, con Argon2id o alternativa robusta aprobada por arquitectura; habilitación en v1 pendiente de decisión del CO.
- [REQUISITO CONFIRMADO] Validar autenticidad e integridad antes de entregar el archivo descifrado.
- [REQUISITO CONFIRMADO] No almacenar contraseñas ni claves en logs.

## 16. Riesgos técnicos y operativos

[PROPUESTA SUJETA A VALIDACIÓN DEL PM Y DEL CTO — entregable 8 del CO; identificación inicial, no evaluación aprobada.]

- [REQUISITO CONFIRMADO] Riesgo: pérdida de clave sin respaldo → mitigación: advertencia explícita y fomento del respaldo.
- [REQUISITO CONFIRMADO] Riesgo: exposición de claves en pantalla, logs o historial → mitigación: advertencia, permisos 0600/ACL de solo propietario, logging seguro.
- [REQUISITO CONFIRMADO] Riesgo: archivos grandes y formatos por bloques no autenticados → mitigación: formato autenticado definido y revisión criptográfica antes de adopción (condición C2).
- [REQUISITO CONFIRMADO] Riesgo: interrupciones y salidas incompletas → mitigación: archivos temporales y renombrado atómico.
- [REQUISITO CONFIRMADO] Riesgo: dependencias no verificadas → mitigación: verificación en Fase 2 con venv, versión fijada, prueba mínima y registro real (condición C1).
- [RISCO DE INFRAESTRUCTURA DEL DEPARTAMENTO — VERIFICADO; FUERA DEL ALCANCE DEL PRODUCTO] Publicación de los servicios de soporte en todas las interfaces: n8n (5678), brain-service (8001) y ollama (11434). Evidencia real aportada por el orquestador: la ejecución de `docker inspect n8n --format '{{json .HostConfig.PortBindings}}'` devolvió `{"5678/tcp":[{"HostIp":"","HostPort":"5678"}]}`, y `docker ps` muestra `0.0.0.0:5678->5678/tcp`, con el mismo patrón para 8001 y 11434. Un HostIp vacío en la inspección corresponde al enlace en todas las interfaces.
- [RECOMENDACIÓN PARA EL DEPARTAMENTO — NO DECISIÓN DEL PRODUCTO] Limitar esos enlaces a `127.0.0.1` mientras no se requiera acceso desde la red local, por reducción de superficie de exposición. Este riesgo no forma parte de BLACKVAULT, no se presenta como decisión del CO del producto y se gestiona en el ámbito de infraestructura del departamento. La antigua decisión 7 del cierre se traslada aquí.
- [PROPUESTA SUJETA A VALIDACIÓN] Riesgo: cambios de alcance no autorizados → mitigación: registro en `DECISIONS.md` y aprobación del CO.
- [PROPUESTA SUJETA A VALIDACIÓN] Riesgo: aporte insuficiente de especialistas → mitigación: revisiones de BA, CTO y PM con evidencia citada antes de la puerta de aprobación.
- [PROPUESTA SUJETA A VALIDACIÓN] Riesgo: puerta de gobernanza interpretada como bloqueo técnico → mitigación: `BLOCKERS.md` distingue claramente la puerta de aprobación (F1-05) de los bloqueos reales (condición C5).

## 17. Dependencias

- [REQUISITO CONFIRMADO] Generador seguro de aleatoriedad del sistema operativo, disponible en macOS, Linux y Windows.
- [CANDIDATA A VERIFICAR EN FASE 2] Biblioteca de AES-256-GCM (candidatas: `cryptography` / `PyNaCl`) y, si aplica, implementación de Argon2id. Criterio: venv + versión fijada + instalación + prueba mínima + registro de versión real y salida. Ninguna está verificada (condición C1).
- [CANDIDATA A VERIFICAR EN FASE 2] Entorno de ejecución del lenguaje elegido y herramienta de empaquetado multiplataforma, esta última condicionada a la decisión 2 (condición C4).
- [REQUISITO CONFIRMADO] Entorno virtual obligatorio; prohibidas instalaciones globales sin autorización.
- [REQUISITO CONFIRMADO] Proceso del Departamento de Ingeniería (17 perfiles) y sus revisiones: BA, CTO/Software Architect, PM, QA, Seguridad y Code Reviewer.
- [SUPUESTO] Terminal con soporte de color ANSI (degradación graceful a texto plano).
- [REQUISITO CONFIRMADO] No hay dependencias de red ni servicios externos en el producto final.

## 18. Criterios de aceptación

[REQUISITO CONFIRMADO — DECLARACIÓN CONDICIONADA] Los criterios siguientes están redactados de forma objetivamente medible. Su verificabilidad plena queda CONDICIONADA a: (a) la resolución de la decisión 5, que habilita CA-07 y la prueba 9; (b) la resolución de la decisión 2, que fija la matriz de sistemas operativos de la prueba 13; (c) la verificación de tecnologías de Fase 2 (condición C1), previa a ejecutar la batería con evidencia; y (d) las aprobaciones documentadas de CA-09. Mientras esas condiciones permanezcan abiertas, los criterios afectados son verificables en su diseño de prueba, no en su resultado. No se afirma que ningún criterio haya pasado ni que «todos los criterios sean verificables» sin esas salvedades. La correspondencia con las pruebas 1-13 y las verificaciones adicionales figura en §19.

- [CA-01] La funcionalidad completa está disponible por consola, sin GUI, navegador ni app web, con el menú numerado 00-09 operativo: cada opción responde y dispone de módulo propio. La operatividad de la opción 09 no exige que la derivación por contraseña esté habilitada mientras la decisión 3 siga abierta; exige que la opción exista y muestre la modalidad como «no disponible en v1 hasta decisión del CO».
- [CA-02 — MEDIBLE] La interfaz cumple la identidad visual definida. Checklist con evidencia visual por elemento: (1) banner ASCII reproducido literalmente según §14; (2) colores verde, cian, blanco y rojo para advertencias, con degradación a texto plano sin ANSI; (3) panel de versión y estado del sistema; (4) menú numerado 00-09 con los nombres del BRIEF §4; (5) indicador de progreso en operaciones largas; (6) mensajes diferenciados de éxito, advertencia y error; (7) separadores visuales; (8) animaciones discretas entendidas como transiciones breves que no bloquean la entrada. No se exige métrica estética.
- [CA-03] El cifrado y el descifrado son correctos: el archivo recuperado es idéntico al original (comparación de hash original vs recuperado).
- [CA-04 — MEDIBLE] La generación, el guardado, la importación y el respaldo de claves funcionan, y se verifica: (a) permisos objetivo aplicados al archivo de clave — modo 0600 en Unix y ACL de solo propietario en Windows — comprobados sobre el archivo creado; (b) metadatos obligatorios presentes en cada clave — identificador único, fecha de creación, algoritmo y versión; (c) importación con validación de formato y exportación/respaldo en Base64 legible. Evidencia: salida de la inspección de permisos y contenido del registro de clave sin material secreto.
- [CA-05] Se detectan la manipulación, el truncado y el uso de una clave incorrecta, cancelando sin salida parcialmente descifrada.
- [CA-06] El archivo original permanece sin modificar ni eliminar; no se sobrescribe nada sin autorización explícita.
- [CA-07 — CONDICIONADO] Los archivos grandes se manejan de forma segura con un formato autenticado definido y revisado. Criterio de verificación, sujeto a decisión 5 y a revisión criptográfica (PROPUESTA SUJETA A REVISIÓN CRIPTOGRÁFICA): cabecera con magic, versión, nonce y metadatos; cabecera autenticada como datos adicionales; etiqueta de autenticación y registro final de cierre que vincule cabecera, número de bloques y longitud total; promoción a salida definitiva solo tras verificar todas las etiquetas y el cierre. No se considera verificable hasta que esa decisión se apruebe y la revisión criptográfica se documente; hasta entonces la prueba 9 queda bloqueada.
- [CA-08] Las 13 pruebas obligatorias pasan con evidencia registrada (§19), después de cerrar C1, C2, C3 y C4.
- [CA-09 — MEDIBLE] Existen documentos de aprobación esperados: aprobación de QA con el registro de las 13 pruebas, aprobación de Seguridad con la revisión criptográfica del formato, y aprobación del Code Reviewer con la verificación estática de que la CLI no importa criptografía. Cada documento debe contener: revisor, fecha, alcance revisado, observaciones citadas y dictamen explícito.
- [CA-10 — MEDIBLE] La documentación está completa. Contenidos mínimos del README: (1) requisitos previos y versión real del entorno; (2) creación del entorno virtual e instalación con versión fijada; (3) comando de ejecución; (4) descripción de las diez opciones del menú; (5) flujo de generación, respaldo e importación de claves; (6) advertencias de pérdida y exposición; (7) formato `.enc` y versión soportada; (8) ejecución de las pruebas y lectura de la evidencia; (9) limitaciones conocidas y decisiones abiertas. Criterio: un entorno limpio sigue el README y ejecuta la batería sin consultar otras fuentes.
- [CA-11] Se respeta la gobernanza: sin código escrito antes de la aprobación del CO, sin secretos en GitHub, sin instalaciones globales no autorizadas y sin publicación no autorizada.
- [CA-12 — VERIFICACIÓN ADICIONAL] Las advertencias de RF-08 y RF-17 se disparan en el momento correcto: la advertencia previa aparece antes de iniciar el cifrado y la advertencia de exposición aparece al mostrar una clave en pantalla. No basta con que los mensajes existan en la interfaz; se registra la secuencia de pasos observada.
- [CA-13 — VERIFICACIÓN ADICIONAL] El formato del archivo cifrado está versionado: la cabecera incluye la versión y las operaciones 06 y 07 informan de ella sin descifrar contenido (RF-19).
- [CA-14 — VERIFICACIÓN ADICIONAL] Un archivo con versión de formato no soportada se rechaza de forma explícita, sin degradar a otra versión ni entregar contenido.
- [CA-15 — VERIFICACIÓN ADICIONAL] Cada operación de cifrado emplea un nonce nuevo, único y aleatorio. Se verifica con evidencia de QA sobre una muestra de operaciones y con inspección del Code Reviewer sobre la implementación del generador; se registra el método y el resultado de ambas comprobaciones (RF-02).

## 19. Estrategia de pruebas

[PROPUESTA SUJETA A VALIDACIÓN DEL PM Y DE QA — entregable 7 del CO; plan de pruebas, no ejecutado.]

- [REQUISITO CONFIRMADO] Plan de pruebas obligatorio: 13 pruebas con evidencia de QA, sin afirmar resultados sin evidencia (BRIEF §11 y §13).
- [REQUISITO CONFIRMADO] Prueba 1 — Cifrado correcto: cifrar un archivo de prueba y verificar que se produce `.enc` íntegro.
- [REQUISITO CONFIRMADO] Prueba 2 — Descifrado correcto: descifrar con la clave correcta y obtener el archivo original.
- [REQUISITO CONFIRMADO] Prueba 3 — Comparación de hash original vs recuperado: coincidencia de hashes.
- [REQUISITO CONFIRMADO] Prueba 4 — Rechazo de clave incorrecta: el sistema rechaza la clave y no genera salida.
- [REQUISITO CONFIRMADO] Prueba 5 — Detección de manipulación: alterar el cifrado y verificar rechazo, incluida la cabecera.
- [REQUISITO CONFIRMADO] Prueba 6 — Detección de truncado: recortar el archivo cifrado y verificar rechazo, incluido el cierre final.
- [REQUISITO CONFIRMADO] Prueba 7 — Rutas inexistentes: el sistema informa del error sin fallos inesperados.
- [REQUISITO CONFIRMADO] Prueba 8 — Archivos vacíos: se cifra un archivo de 0 bytes y se verifica el comportamiento documentado. [RECOMENDACIÓN PROPUESTA — SUJETA A VALIDACIÓN DEL CTO Y SEGURIDAD] Comportamiento esperado propuesto: permitir el cifrado de entrada vacía; la operación produce una etiqueta de autenticación de 16 bytes sin cuerpo de datos; el descifrado devuelve un archivo vacío y el hash SHA-256 del archivo recuperado coincide con el de la entrada vacía. Este criterio no se adopta como requisito hasta su validación por el CTO y Seguridad; si se rechaza, se documenta la alternativa antes de ejecutar la batería.
- [REQUISITO CONFIRMADO — CONDICIONADO A LA DECISIÓN 5] Prueba 9 — Archivos grandes: procesamiento seguro con formato autenticado definido y revisado, sin salida hasta verificar todas las etiquetas y el cierre. Queda bloqueada mientras la decisión 5 y la revisión criptográfica (condición C2) no se resuelvan; no se afirma resultado sin ese prerequisite.
- [REQUISITO CONFIRMADO] Prueba 10 — Protección ante sobrescrituras: se requiere autorización explícita.
- [REQUISITO CONFIRMADO] Prueba 11 — Interrupciones: no queda salida incompleta que parezca válida.
- [REQUISITO CONFIRMADO] Prueba 12 — No exposición de claves en logs: inspección de logs, reportes y configuración.
- [REQUISITO CONFIRMADO] Prueba 13 — Pruebas en SO soportados: ejecutar la batería en cada sistema operativo incluido en el alcance y registrar evidencia por SO.
- [PROPUESTA SUJETA A VALIDACIÓN DEL CO] La selección concreta de sistemas operativos de la primera entrega depende de la decisión 2; si algún SO no está disponible, se declara la limitación y no se afirma cobertura. La idea de priorizar macOS no es un requisito confirmado.
- [PROPUESTA SUJETA A VALIDACIÓN] Verificaciones adicionales sin numerar en el BRIEF: disparo de advertencias en el momento correcto (CA-12), versionado del formato (CA-13), rechazo de versión no soportada (CA-14) y unicidad/aleatoriedad de nonce (CA-15), esta última con evidencia de QA e inspección del Code Reviewer.
- [PROPUESTA SUJETA A VALIDACIÓN] Niveles de prueba sugeridos: unitarias (core criptográfico, validación de formato, manejo de errores, permisos de clave), integración (flujos completos de cifrado/descifrado) y de aceptación (los 13 casos con evidencia). La verificación estática de que la CLI no importa criptografía se registra como evidencia adicional.
- [PROPUESTA SUJETA A VALIDACIÓN] Cada caso debe registrar: comando ejecutado, entrada, salida observada, código de salida, SO y versión real de dependencias. Sin ese registro no se considera aprobado.
- [RECOMENDACIÓN] La verificación de tecnologías de Fase 2 (sección 11, condición C1) es requisito previo a ejecutar la batería.

### 19.1 Matriz CA ↔ pruebas 1-13 y verificaciones adicionales

[REQUISITO CONFIRMADO — trazabilidad de la afirmación de alineación de §18. Las celdas «verificación adicional» no son pruebas del BRIEF y se ejecutan con el mismo estándar de evidencia.]

| Criterio | Pruebas del BRIEF §13 que lo evidencian | Verificaciones adicionales |
|---|---|---|
| CA-01 | 13 | Comprobación de que la opción 09 existe y muestra la derivación por contraseña como no disponible en v1 mientras la decisión 3 esté abierta. |
| CA-02 | Ninguna directa | Checklist visual de §18 con evidencia de los ocho elementos, banner literal incluido. |
| CA-03 | 1, 2, 3, 8 | Registro de hashes original y recuperado, también para la entrada vacía si se aprueba su comportamiento. |
| CA-04 | 1, 2, 4, 12 | Inspección de permisos 0600/ACL de solo propietario y de los cuatro metadatos obligatorios. |
| CA-05 | 4, 5, 6 | Comprobación de ausencia de salida parcial. |
| CA-06 | 1, 10, 11 | Comparación del original antes y después; registro de la confirmación de sobrescritura. |
| CA-07 | 9 (bloqueada por decisión 5) | Revisión criptográfica documentada del formato autenticado. |
| CA-08 | 1 a 13 | Cierre previo de C1, C2, C3 y C4. |
| CA-09 | Ninguna directa | Tres documentos de aprobación con revisor, fecha, alcance y dictamen. |
| CA-10 | Ninguna directa | Ejecución desde entorno limpio siguiendo solo el README. |
| CA-11 | Ninguna directa | Revisión de F1-05, instalaciones y contenido publicado. |
| CA-12 | Ninguna directa | CA-12: secuencia observada de las advertencias RF-08 y RF-17. |
| CA-13 | Ninguna directa | CA-13: inspección de la versión en la cabecera y en las opciones 06 y 07. |
| CA-14 | 5 (variante de cabecera) | CA-14: archivo con versión no soportada rechazado sin degradación. |
| CA-15 | Ninguna directa | CA-15: evidencia de QA e inspección del Code Reviewer sobre el nonce. |

Nota de cobertura inversa: la prueba 7 (rutas inexistentes) queda cubierta por CA-03 y CA-06 junto con RNF-04 y RNF-13, y la prueba 8 por CA-03 y CA-10. Toda prueba 1-13 aparece en al menos una celda; todo CA dispone de prueba o verificación adicional.

## 20. Fases de implementación

Nota histórica: esta sección describe la propuesta aprobada al cierre de Fase 1. El estado vigente de cada fase está en `PROJECT_STATUS.md`.

[PROPUESTA SUJETA A VALIDACIÓN DEL PM — secuencia alineada con TASK_BOARD.md y PROJECT_STATUS.md.]

- [REQUISITO CONFIRMADO] Fase 1 — Especificación (Spec Writer): EN CURSO; entregable `docs/spec/BLACKVAULT-SPEC.md` (este documento, reelaborado tras BA y CTO).
- [REQUISITO CONFIRMADO] Fase 1 — Revisión de requisitos (Business Analyst): REALIZADA; entregable `docs/reviews/BA-REVIEW.md`, con 13 hallazgos recogidos en esta spec y en el anexo final.
- [REQUISITO CONFIRMADO] Fase 1 — Arquitectura y bibliotecas (CTO / Software Architect): REALIZADA como revisión preliminar; entregable `docs/reviews/CTO-ARCHITECTURE.md`, veredicto VIABLE CON CONDICIONES, condiciones C1 a C5 reflejadas aquí.
- [REQUISITO CONFIRMADO] Fase 1 — Plan de ejecución (Project Manager): PENDIENTE; entregable `docs/plan/PM-EXECUTION-PLAN.md`.
- [REQUISITO CONFIRMADO] Puerta F1-05 — Aprobación explícita del CO antes de código: BLOQUEADO POR USUARIO; ninguna tarea de implementación puede iniciarse antes de esta aprobación (condición C5).
- [PROPUESTA SUJETA A VALIDACIÓN — RESPONSABLE PROPUESTO: Senior Backend Engineer, con revisión del CTO] Fase 2 — Verificación de entorno y tecnologías: crear venv, fijar versión concreta, instalar candidatas, ejecutar prueba mínima real, registrar versión y salida, y cerrar el entregable 4, hoy PARCIAL. Cerrar también las decisiones pendientes del CO 2, 3, 4 y 5.
- [PROPUESTA SUJETA A VALIDACIÓN] Fase 3 — Diseño e implementación modular (núcleo, claves, archivos, integridad, CLI) previa aprobación; el módulo de streaming permanece bloqueado hasta revisión criptográfica.
- [PROPUESTA SUJETA A VALIDACIÓN] Fase 4 — Pruebas automatizadas (13 casos y verificaciones adicionales), QA, Seguridad y Code Review.
- [PROPUESTA SUJETA A VALIDACIÓN] Fase 5 — Documentación final (README) y verificación de ejecución desde entorno limpio.
- [PROPUESTA SUJETA A VALIDACIÓN] Fase 6 — Auditoría independiente y, solo con autorización del CO, publicación/despliegue.

## 21. Estimación de complejidad y esfuerzo

[PROPUESTA SUJETA A VALIDACIÓN DEL PM — entregable 9 del CO; estimación preliminar, no aprobada.]

- [PROPUESTA SUJETA A VALIDACIÓN] Complejidad global: media-alta, por los requisitos criptográficos, el manejo seguro de archivos y la multiplataforma.
- [PROPUESTA SUJETA A VALIDACIÓN] Desglose por entregable:

| Entregable | Estado en Fase 1 | Complejidad estimada | Observación |
|---|---|---|---|
| 1. Especificación de 22 secciones | Cerrado en esta versión | Media | Reelaborado tras 13 hallazgos BA y 5 condiciones CTO. |
| 2. Arquitectura propuesta | Propuesta | Media | Revisión del CTO recibida; pendiente de validación. |
| 3. Estructura de directorios | Propuesta | Baja | Revisión del CTO recibida. |
| 4. Selección de bibliotecas | PARCIAL | Media | Requiere verificación real en Fase 2; responsable propuesto en §11 y §20. |
| 5. Modelo de amenazas | Propuesta | Media | Revisión de Seguridad pendiente. |
| 6. Estrategia de gestión de claves | Propuesta | Alta | Punto crítico del diseño. |
| 7. Plan de pruebas | Propuesta | Media | 13 casos más verificaciones adicionales, con evidencia. |
| 8. Riesgos identificados | Propuesta | Baja | Consolidación del PM; riesgo de puertos tratado fuera del producto. |
| 9. Estimación de fases | Propuesta | Media | Depende de las decisiones del CO. |

- [PROPUESTA SUJETA A VALIDACIÓN] Esfuerzo: a estimar en unidades concretas por el PM una vez resueltas las decisiones pendientes; este Spec Writer no fija cifras sin base verificada.
- [SUPUESTO] La verificación de bibliotecas, la revisión del formato por bloques y las pruebas multiplataforma son los factores de mayor incertidumbre en la estimación.
- [RECOMENDACIÓN] Registrar la estimación definitiva en `docs/plan/PM-EXECUTION-PLAN.md` y reflejar los cambios en `DECISIONS.md`.

## 22. Definition of Done

- [REQUISITO CONFIRMADO] El entregable de Fase 1 está completo cuando:
  1. Existe `docs/spec/BLACKVAULT-SPEC.md` con las 22 secciones requeridas.
  2. Cada contenido está etiquetado como REQUISITO CONFIRMADO, SUPUESTO, RECOMENDACIÓN o PROPUESTA SUJETA A VALIDACIÓN, con las variantes definidas en las convenciones; ninguna tecnología se declara verificada sin evidencia y el entregable 4 aparece como PARCIAL.
  3. Los criterios de aceptación están numerados, son medibles en su redacción, su verificabilidad está declarada de forma condicionada (§18) y existe la matriz CA ↔ pruebas 1-13 con verificaciones adicionales (§19).
  4. El documento cierra con la lista numerada de decisiones pendientes del CO, en lenguaje de negocio y con una propuesta recomendada por cada una, más el anexo de resolución de hallazgos.
  5. El BA y el CTO han revisado la spec con observaciones citadas y registradas; la consolidación del PM queda como siguiente paso.
  6. La puerta F1-05 (aprobación explícita del CO previa a código) permanece respetada.
  7. Ninguna decisión del CO se presenta como aprobada, ningún formato por bloques se da por validado sin revisión criptográfica y el riesgo de puertos del departamento se mantiene fuera del alcance del producto.
- [REQUISITO CONFIRMADO] El producto BLACKVAULT se considera terminado cuando, además de lo anterior, cumple la sección 18 (criterios de aceptación), supera las 13 pruebas y las verificaciones adicionales con evidencia, cuenta con aprobación de QA/Seguridad/Code Reviewer y se ejecuta desde entorno limpio siguiendo el README.
- [REQUISITO CONFIRMADO] Ninguna afirmación de «hecho» o «probado» sin evidencia verificable; ninguna publicación sin autorización del CO.

---

## Decisiones pendientes del CO (sin resolver)

[REQUISITO CONFIRMADO — que estas decisiones estén abiertas es un hecho verificable; ninguna se presenta como aprobada. Cada propuesta recomendada es PROPUESTA SUJETA A VALIDACIÓN del CO. Coherente con `DECISIONS.md`.]

1. **Ruta definitiva del proyecto.** Confirmar dónde vivirá BLACKVAULT de forma permanente. Propuesta recomendada: adoptar `/Users/ing_juan/Desktop/BlackVault` como ruta definitiva, que ya es el directorio de trabajo de los documentos de Fase 1.
2. **Alcance multiplataforma de la primera entrega (PROPUESTA SUJETA A VALIDACIÓN del CO; decisión 2, condición C4).** Confirmar si la primera versión debe funcionar en macOS, Linux y Windows a la vez o si se prioriza una plataforma. El BRIEF no condiciona la primera entrega: la priorización de macOS es únicamente esta propuesta. Propuesta recomendada: entregar primero la plataforma de ejecución actual (macOS) con el núcleo portable y dejar Linux/Windows para una entrega inmediata posterior tras verificar el empaquetado.
3. **Habilitación de Argon2id en v1 (decisión 3, condición C3).** Decidir si la derivación de clave desde contraseña se incluye ya en la primera versión o en una fase posterior. Propuesta recomendada: no habilitarla en v1; mantener como modalidad opcional planeada y decidir tras la verificación de la biblioteca y la revisión del CTO, para reducir superficie de ataque y complejidad iniciales. Mientras no se decida, la opción 09 muestra la modalidad como no disponible en v1.
4. **Biblioteca definitiva tras verificación (decisión 4, condición C1).** Confirmar qué biblioteca criptográfica se adopta una vez verificada en entorno virtual. Propuesta recomendada: verificar `cryptography` (AESGCM) como primera opción frente a `PyNaCl` mediante venv, versión fijada, prueba mínima de cifrado/descifrado y registro de versión real, y adoptar la que pase con evidencia.
5. **Formato autenticado para archivos grandes (decisión 5, condición C2).** Definir el esquema de procesamiento por bloques tras revisión criptográfica. Propuesta recomendada: aprobar un formato con cabecera autenticada como datos adicionales, nonce de unicidad estricta, etiqueta y registro final de cierre, sujeto a revisión del CTO y Seguridad antes de cualquier implementación; no improvisar AES-GCM por bloques. Hasta entonces CA-07 y la prueba 9 permanecen bloqueados.
6. **Política de respaldo de claves.** Definir retención, ubicación por defecto del almacén de claves y procedimiento de respaldo. Propuesta recomendada: archivos de clave en un almacén con permisos 0600 en Unix o ACL de solo propietario en Windows, respaldo manual en Base64 bajo responsabilidad del usuario, sin copias en la nube ni envío a servicios externos, con advertencia clara de irrecuperabilidad sin respaldo.

La antigua decisión 7 (puertos Docker) no es una decisión del producto: se registra en §16 como riesgo de infraestructura del departamento, con evidencia verificada y recomendación dirigida al departamento.

Regla de gobernanza aplicable: ninguna de estas decisiones se ha tomado. Las decisiones operativas de Nivel 2 se documentarán en `DECISIONS.md` con revisión del CTO y del PM, sin volver al CO salvo cambio de alcance o decisión crítica. Queda prohibido escribir o modificar código hasta la aprobación explícita del CO (F1-05).

---

## ANEXO — Resolución de hallazgos BA y condiciones CTO

[REQUISITO CONFIRMADO — registro de trazabilidad. Ninguna acción de este anexo supone aprobación de alcance ni autorización de código.]

| Hallazgo | Acción realizada | Sección donde quedó |
|---|---|---|
| H-01 — CA-07 y prueba 9 dependen de formato no definido | CA-07 y prueba 9 condicionados a decisión 5; criterio de verificación del formato autenticado (cabecera con magic/versión/nonce/metadatos, cabecera como datos adicionales autenticados, cierre final anti-truncado) etiquetado como PROPUESTA SUJETA A REVISIÓN CRIPTOGRÁFICA, sin aprobar | §12, §18 CA-07, §19 prueba 9, decisión 5 |
| H-02 — Afirmación global de verificabilidad | Declaración condicionada en §18; matriz CA ↔ pruebas 1-13 y verificaciones adicionales; CA-02, CA-04, CA-09 y CA-10 convertidos en criterios medibles; §22 ajustado | §18, §19.1, §22 |
| H-03 — «macOS primero» como requisito confirmado | Retirado de bloques confirmados; compatibilidad multiplataforma queda como requisito del BRIEF y la priorización de macOS solo como PROPUESTA SUJETA A VALIDACIÓN del CO | §1, §6.1, §19, decisión 2 |
| H-04 — Entregable 4 sin cerrar | Declarado PARCIAL al cierre de Fase 1; tarea explícita de Fase 2 de verificación en venv con versión fijada y prueba mínima, con responsable propuesto Senior Backend Engineer + CTO | §11, §20, §21 |
| H-05 — Puertos en 0.0.0.0 sin evidencia y fuera de producto | Reclasificado como RISCO DE INFRAESTRUCTURA DEL DEPARTAMENTO verificado, con evidencia de `docker inspect` y `docker ps` citada; retirada la decisión 7 del alcance del producto | §16, §2, §13, cierre de decisiones |
| H-06 — Advertencias sin CA ni prueba | CA-12 verifica disparo en el momento correcto de RF-08 y RF-17, no solo presencia visual; RF-08 y RF-17 lo referencian | §7, §8, §18 CA-12, §19 |
| H-07 — Versionado sin CA ni prueba | CA-13 verifica versión en cabecera y CA-14 rechazo de versión no soportada; RF-19 y §15.1 actualizados | §8 RF-19, §12, §15.1, §18 CA-13/CA-14 |
| H-08 — Nonce sin verificación explícita | CA-15 asigna la verificación a evidencia de QA e inspección del Code Reviewer; RF-02 y §19 lo referencian | §8 RF-02, §15.1, §18 CA-15, §19 |
| H-09 — Permisos y metadatos sin definir | Permisos objetivo: modo 0600 en Unix, ACL de solo propietario en Windows; metadatos obligatorios: ID único, fecha de creación, algoritmo y versión; reflejado en RF-14/RF-16, CA-04 y §15.2 | §8 RF-14/RF-16, §15.2, §18 CA-04 |
| H-10 — Prueba 8 sin comportamiento esperado | Comportamiento propuesto como RECOMENDACIÓN PROPUESTA: cifrar entrada vacía, etiqueta de 16 bytes, descifrado vacío y hash SHA-256 coincidente, sujeto a validación del CTO y Seguridad | §19 prueba 8 |
| H-11 — Argon2id: opción 09 indeterminada | Opción 09 visible y operativa; derivación por contraseña mostrada como «no disponible en v1 hasta decisión del CO»; CA-01 no exige que esté habilitada | §7 [09], §8 RF-18, §18 CA-01, decisión 3 |
| H-12 — Exclusiones sin respaldo | Exclusiones mantenidas como SUPUESTO con nota de que deben registrarse en `DECISIONS.md`; el orquestador realizará el registro | §6.2 |
| H-13 — Banner ASCII no reproducido | Banner del BRIEF §3 reproducido literalmente en §14, además de la referencia | §14 |

| Condición CTO | Estado reflejado | Sección donde quedó |
|---|---|---|
| C1 — Verificación real de tecnologías | Ninguna biblioteca verificada; CANDIDATA A VERIFICAR con venv, versión fijada, prueba mínima y registro; entregable 4 PARCIAL | Preámbulo de condiciones, §11, §17, §20 |
| C2 — Formato autenticado para archivos grandes | Bloqueado hasta revisión criptográfica; CA-07 y prueba 9 condicionados | Preámbulo de condiciones, §10.1, §12, §15.1, §18, §19 |
| C3 — Argon2id en v1 | Decisión abierta; no habilitado por defecto; opción 09 refleja el estado | Preámbulo de condiciones, §7, §8, decisión 3 |
| C4 — Alcance multiplataforma y empaquetado | Decisión abierta; macOS solo como propuesta; empaquetado condicionado | Preámbulo de condiciones, §1, §6.1, §19, decisión 2 |
| C5 — Puerta de gobernanza | F1-05 sigue bloqueada; ninguna implementación autorizada | Preámbulo de condiciones, §20, §22 |

Cierre: este documento es una propuesta en revisión. No autoriza implementación, no declara tecnología verificada, no aprueba el formato por bloques y no sustituye la aprobación explícita del CO (F1-05).
