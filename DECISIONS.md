# BLACKVAULT — Registro de decisiones

## Decisiones del CO (confirmadas)
- Crear la herramienta BLACKVAULT con alcance y requisitos detallados en la solicitud inicial.
- Interfaz exclusivamente CLI; sin GUI, navegador ni aplicación web.
- AES-256-GCM como cifrado autenticado; RNG del SO; nonce único; sin algoritmos propios.
- Proceso del Departamento de Ingeniería aplicado desde Fase 1.
- DETENERSE Y ESPERAR APROBACIÓN EXPLÍCITA ANTES DE ESCRIBIR O MODIFICAR CÓDIGO.
- APROBACIÓN CONCEDIDA (sesión 2026-11-27): «tienes la autorización para la realización de los puntos». Se interpreta como autorización para ejecutar el plan del PM, aplicando las recomendaciones de las decisiones 1-6. Si el CO desea otra opción, se revierte solo la decisión afectada.

## Decisiones pendientes del CO (sin resolver)
1. Confirmar la ruta definitiva del proyecto (se propone <HOME>/Desktop/BlackVault; los documentos de Fase 1 se están generando ahí como directorio de trabajo).
2. Confirmar el alcance multiplataforma final (macOS/Linux/Windows) o priorizar una plataforma para la primera entrega.
3. Definir si se habilita la modalidad opcional de derivación de clave desde contraseña (Argon2id) desde la primera versión o en una fase posterior.
4. Confirmar la biblioteca criptográfica definitiva una vez verificada en entorno virtual (candidatas: `cryptography` / `PyNaCl` en Python, u otra que proponga el CTO).
5. Definir el formato autenticado para archivos grandes (streaming con chunks autenticados) tras revisión criptográfica del CTO/Seguridad.
6. Definir política de retención/respaldo de claves y ubicación por defecto del almacén de claves.

Regla: ninguna de estas decisiones se presenta como aprobada. Las decisiones operativas de Nivel 2 se documentarán aquí con revisión del CTO y del PM.

## Resolución bajo autorización general del CO (2026-11-27)
1. Ruta definitiva: `<HOME>/Desktop/BlackVault` (directorio ya existente con toda la documentación).
2. Primera entrega: macOS con núcleo portable; Linux y Windows en entrega posterior. Registrado como decisión operativa con recomendación del CTO/PM; si el CO quiere las tres plataformas en v1, se revierte esta decisión y se reestima.
3. Argon2id: NO se habilita en v1; la opción 09 lo muestra como «no disponible en v1».
4. Biblioteca criptográfica: se decide en Fase 2 con evidencia real (venv, versión fijada, prueba mínima); candidatas `cryptography`/AESGCM y `PyNaCl`. Sin declaración de verificada hasta registrar versión y salida.
5. Formato para archivos grandes: diseñado en Fase 2 y sometido a revisión de Seguridad. Dictamen real en `docs/reviews/SEC-FORMAT-REVIEW.md`: **APROBADO CON CONDICIONES** con 12 hallazgos y decisión operativa **streaming NO PUEDE implementarse todavía**. En consecuencia `core/streaming.py` permanece reservado, CA-07 y prueba 9 siguen SKIP, y el límite de 64 MiB muestra error claro. Requiere resolución de F-01, F-03, F-04, F-05 y F-06 antes de habilitar streaming.
6. Almacén de claves: directorio `~/.blackvault/keys` con permisos 0600 en Unix / ACL solo propietario en Windows; respaldo mediante exportación Base64 y advertencia de irrecuperabilidad.
7. Puertos Docker 0.0.0.0: se mantiene la configuración existente (no es parte del producto) y se reporta como riesgo de infraestructura; limitar a 127.0.0.1 requiere recrear contenedores y no está autorizado en este alcance.
8. Umbral de modo de operación única: 64 MiB (decisión operativa Nivel 2 registrada en Fase 2). Por encima se rechaza con mensaje de streaming pendiente de aprobación de Seguridad; no es un límite criptográfico, sino operativo.

## Cambio de alcance solicitado por el CO (2026-11-27)
9. Incremento v1.1: añadir modo streaming autenticado y soporte para carpetas, para permitir cifrar el directorio `<HOME>/Downloads/Photos/Photos-1-001` (708 archivos, 1.3 GB). El CO eligió explícitamente esta opción sobre el cifrado por partes o archivo por archivo. Requiere: spec nueva (22 secciones), revisión BA/CTO, dictamen de Seguridad que cierre F-01..F-12 y C-01..C-08 ANTES de implementar, implementación, QA, auditoría de código y documentación. La publicación de este incremento en GitHub requiere autorización expresa adicional.
10. Formato de salida para carpetas (v1.1-1): el CO eligió **B1, contenedor único `.bvault` con manifiesto cifrado**, sobre el árbol espejo. Queda cerrada la decisión de producto; los criterios y pruebas de la spec deben escribirse para B1.
11. La exclusión v1.0 de directorios (spec v1.0 §6.2 y este archivo §38) queda **supernumerada** por el punto 9: directorios completos entran en alcance en v1.1.

## Decisiones v1.1-2..8 registradas (Nivel 2, PM con revisión CTO)
2. Umbral de streaming: 64 MiB configurable; el descifrado no reevalúa el umbral, usa `kind`/versión de la cabecera.
3. Metadatos del sistema de archivos: NO se conservan en v1.1 (permisos, propietario, fechas quedan fuera); se preservan rutas relativas, nombres y contenido.
4. Interfaz: nuevas opciones [10] Encrypt Folder y [11] Decrypt Folder; se conserva el contrato 00-09.
5. Enlaces simbólicos y tipos no regulares: rechazo estricto (el directorio objetivo tiene 0 enlaces simbólicos).
6. Instantánea: archivos añadidos después de enumerar se excluyen con advertencia previa; borrado, renombrado o modificación durante la operación aborta sin salida.
7. Publicación en GitHub del incremento: decisión separada, requiere autorización expresa del CO (no incluida en la autorización v1.0).
8. Espacio y cotas: `MAX_FILE_SIZE` configurable con valor de prueba ≥1.3 GB + margen; comprobación de espacio libre ≈2× el volumen más margen; `chunk_size` 1 MiB por defecto, `MAX_CHUNK_SIZE` 64 MiB, `MAX_ENTRIES` 100000 y longitud máxima de ruta 4096 bytes, sujetos a validación con datos reales (C-03). Presupuesto GCM: contador global monótono por clave, 2^32 invocaciones, reserva atómica crash-safe con quema de rangos.
12. Activación de streaming: autorizada por Seguridad en `docs/reviews/V11-SEC-FINAL-CLOSURE.md` (CONDICIONES CERRADAS CON OBSERVACIONES). `STREAMING_APPROVED=True`; opciones [10]/[11] disponibles; 115 pruebas pasan y 0 SKIP.
13. Operación real ejecutada a petición del CO: cifrado de `<HOME>/Downloads/Photos/Photos-1-001` a `Photos-1-001.bvault` con la clave `7d83…d05e`; verificación [06] correcta; restauración a temporal con 708/708 archivos, árbol y hash idénticos. Evidencia: `docs/evidence/V11-REAL-FOLDER.md`.
14. Incremento v1.2 solicitado por el CO (2026-11-27): aceptar archivos individuales de cualquier tamaño y tipo en `[01]`/`[02]` mediante el mismo pipeline de streaming v2, y sustituir el error genérico de cota por un error explícito de espacio insuficiente. Hallazgo real: `Photos-1-005` (5.1 GiB, 1326 archivos regulares) fue rechazado con «Formato o cota no soportada» cuando el disco tenía 2.5 GiB libres y la guarda exige ≈2× el volumen. Requiere spec y dictamen de Seguridad antes de implementar; la publicación en GitHub sigue requiriendo autorización expresa.
15. Decisiones v1.2 del CO: (D-1) archivos individuales v2 usan extensión `.bvault`; `.enc` queda reservado a v1; (D-2) guarda de espacio por defecto ≈2× + 64 MiB, con variable de entorno opcional para reducir el factor hasta un mínimo de 1.0, sujeta a dictamen de Seguridad. Con 1.8 GiB libres en ese momento seguía siendo imposible cifrar 5.1 GiB.
16. Cierre de decisiones operativas v1.2 antes de Fase 3 (registradas por PM/CTO con el dictamen `V12-SEC-DESIGN.md`): D-3 → `[07]` sin clave muestra etiqueta explícita «sin verificar» y nunca presenta campos no autenticados como fiables; D-5 → el CO autoriza la implementación de `[01]`/`[02]` al solicitar esta actualización; D-9 → `STREAM_MAX_FILE_SIZE` pasa a 8 GiB por defecto conservando `BLACKVAULT_STREAM_MAX_FILE_SIZE` (no se elimina la cota); D-10 → sufijo determinista propio: v1 `.enc` → `.dec`; v2 individual `.bvault` → `_file.dec`; v2 carpeta `.bvault` → `_restored`. D-6 (espacio para prueba real), D-7 (publicación) y D-8 (multiplataforma) siguen pendientes/separadas.
17. Espacio verificado en el momento de la autorización de Fase 3: `df -h <HOME>/Downloads` → 31 GiB libres (177 GiB total, 81 % usado). Con factor 2.0 se requieren ≈10.3 GiB para `Photos-1-005` (5.1 GiB): el espacio actual SÍ alcanza. `P-V12-REAL` seguirá marcada PENDIENTE hasta ejecutarse y verificarse con evidencia.
18. v1.2 TERMINADA Y AUDITADA: 151 pruebas pasan, QA APROBADO CON CONDICIONES (condiciones documentales corregidas), Code Reviewer APROBADO, Seguridad diseño APROBADO CON CONDICIONES. `STREAM_MAX_FILE_SIZE=8 GiB`, guarda compartida, `InsufficientSpaceError`, factor configurable y sufijos operativos. `P-V12-REAL` NO ejecutada: `<HOME>/Downloads/Photos/Photos-1-005` ya no existe en el entorno. Publicación en GitHub realizada y verificada: commit `0ba047c`, rama `main`.

## Decisiones operativas registradas (Nivel 2)
- Modelo de subagents: se reemplazó `meituan/longcat-2.5:free` (retirado) por `tencent/hy4-flash:free` en el enrutamiento principal de `advanced-delegation`. El CO autorizó explícitamente "arreglar primero los subagents (modelo/fallback/créditos)". Evidencia: prueba de delegación devolvió OK.
- Infraestructura del departamento: el CO ordenó iniciar el departamento en Docker. Se iniciaron `ollama`, `brain-service` y `n8n` con su configuración existente (volúmenes y puertos previos), sin recrear contenedores.
- Pendiente de decisión del CO: publicación de puertos en 0.0.0.0 (n8n 5678, BRAIN 8001, Ollama 11434). Recomendación: limitar a 127.0.0.1 si no se necesita acceso desde la red local. Evidencia real: `docker inspect n8n --format '{{json .HostConfig.PortBindings}}'` → `{"5678/tcp":[{"HostIp":"","HostPort":"5678"}]}`; `docker ps` → `0.0.0.0:5678->5678/tcp` (análogo para 8001 y 11434). Se gestiona como riesgo de infraestructura del departamento, no como decisión del producto BLACKVAULT.
- Exclusiones propuestas por el Spec Writer (hallazgo H-12 del BA) registradas como SUPUESTOS pendientes de confirmación: cifrado de directorios completos, procesamiento por lotes, nube, control de acceso por usuarios y recuperación sin clave quedan fuera de la primera entrega. Requieren confirmación del CO antes de tratarse como alcance aprobado.
- Umbral de archivo único (H-14): **64 MiB (Nivel 2)**. Valor documentado desde Fase 2 y expuesto en la opción 09; se mantiene como límite de seguridad mientras no haya medición de rendimiento (RNF-12 lo deja pendiente) ni aprobación criptográfica para streaming. Por encima se rechaza con mensaje explícito; no se habilita ninguna forma de streaming.
- Limitación conocida de permisos en Windows (H-10/H-02): en la primera entrega (macOS) los archivos de clave se crean con modo 0600 desde la creación y un fallo de chmod aborta la operación. En Windows `os.chmod` no establece una ACL de solo propietario y `is_restricted` devuelve `False`: no se afirma conformidad con RF-16 en ese sistema. Documentar al usuario en la guía de instalación (Technical Writer) y reevaluar en la entrega multiplataforma.
