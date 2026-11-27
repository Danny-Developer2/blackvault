# BLACKVAULT — Registro de decisiones

## Decisiones del CO (confirmadas)
- Crear la herramienta BLACKVAULT con alcance y requisitos detallados en la solicitud inicial.
- Interfaz exclusivamente CLI; sin GUI, navegador ni aplicación web.
- AES-256-GCM como cifrado autenticado; RNG del SO; nonce único; sin algoritmos propios.
- Proceso del Departamento de Ingeniería aplicado desde Fase 1.
- DETENERSE Y ESPERAR APROBACIÓN EXPLÍCITA ANTES DE ESCRIBIR O MODIFICAR CÓDIGO.
- APROBACIÓN CONCEDIDA (sesión 2026-11-27): «tienes la autorización para la realización de los puntos». Se interpreta como autorización para ejecutar el plan del PM, aplicando las recomendaciones de las decisiones 1-6. Si el CO desea otra opción, se revierte solo la decisión afectada.

## Decisiones pendientes del CO (sin resolver)
1. Confirmar la ruta definitiva del proyecto (se propone /Users/ing_juan/Desktop/BlackVault; los documentos de Fase 1 se están generando ahí como directorio de trabajo).
2. Confirmar el alcance multiplataforma final (macOS/Linux/Windows) o priorizar una plataforma para la primera entrega.
3. Definir si se habilita la modalidad opcional de derivación de clave desde contraseña (Argon2id) desde la primera versión o en una fase posterior.
4. Confirmar la biblioteca criptográfica definitiva una vez verificada en entorno virtual (candidatas: `cryptography` / `PyNaCl` en Python, u otra que proponga el CTO).
5. Definir el formato autenticado para archivos grandes (streaming con chunks autenticados) tras revisión criptográfica del CTO/Seguridad.
6. Definir política de retención/respaldo de claves y ubicación por defecto del almacén de claves.

Regla: ninguna de estas decisiones se presenta como aprobada. Las decisiones operativas de Nivel 2 se documentarán aquí con revisión del CTO y del PM.

## Resolución bajo autorización general del CO (2026-11-27)
1. Ruta definitiva: `/Users/ing_juan/Desktop/BlackVault` (directorio ya existente con toda la documentación).
2. Primera entrega: macOS con núcleo portable; Linux y Windows en entrega posterior. Registrado como decisión operativa con recomendación del CTO/PM; si el CO quiere las tres plataformas en v1, se revierte esta decisión y se reestima.
3. Argon2id: NO se habilita en v1; la opción 09 lo muestra como «no disponible en v1».
4. Biblioteca criptográfica: se decide en Fase 2 con evidencia real (venv, versión fijada, prueba mínima); candidatas `cryptography`/AESGCM y `PyNaCl`. Sin declaración de verificada hasta registrar versión y salida.
5. Formato para archivos grandes: diseñado en Fase 2 y sometido a revisión de Seguridad. Dictamen real en `docs/reviews/SEC-FORMAT-REVIEW.md`: **APROBADO CON CONDICIONES** con 12 hallazgos y decisión operativa **streaming NO PUEDE implementarse todavía**. En consecuencia `core/streaming.py` permanece reservado, CA-07 y prueba 9 siguen SKIP, y el límite de 64 MiB muestra error claro. Requiere resolución de F-01, F-03, F-04, F-05 y F-06 antes de habilitar streaming.
6. Almacén de claves: directorio `~/.blackvault/keys` con permisos 0600 en Unix / ACL solo propietario en Windows; respaldo mediante exportación Base64 y advertencia de irrecuperabilidad.
7. Puertos Docker 0.0.0.0: se mantiene la configuración existente (no es parte del producto) y se reporta como riesgo de infraestructura; limitar a 127.0.0.1 requiere recrear contenedores y no está autorizado en este alcance.
8. Umbral de modo de operación única: 64 MiB (decisión operativa Nivel 2 registrada en Fase 2). Por encima se rechaza con mensaje de streaming pendiente de aprobación de Seguridad; no es un límite criptográfico, sino operativo.

## Decisiones operativas registradas (Nivel 2)
- Modelo de subagents: se reemplazó `meituan/longcat-2.5:free` (retirado) por `tencent/hy4-flash:free` en el enrutamiento principal de `advanced-delegation`. El CO autorizó explícitamente "arreglar primero los subagents (modelo/fallback/créditos)". Evidencia: prueba de delegación devolvió OK.
- Infraestructura del departamento: el CO ordenó iniciar el departamento en Docker. Se iniciaron `ollama`, `brain-service` y `n8n` con su configuración existente (volúmenes y puertos previos), sin recrear contenedores.
- Pendiente de decisión del CO: publicación de puertos en 0.0.0.0 (n8n 5678, BRAIN 8001, Ollama 11434). Recomendación: limitar a 127.0.0.1 si no se necesita acceso desde la red local. Evidencia real: `docker inspect n8n --format '{{json .HostConfig.PortBindings}}'` → `{"5678/tcp":[{"HostIp":"","HostPort":"5678"}]}`; `docker ps` → `0.0.0.0:5678->5678/tcp` (análogo para 8001 y 11434). Se gestiona como riesgo de infraestructura del departamento, no como decisión del producto BLACKVAULT.
- Exclusiones propuestas por el Spec Writer (hallazgo H-12 del BA) registradas como SUPUESTOS pendientes de confirmación: cifrado de directorios completos, procesamiento por lotes, nube, control de acceso por usuarios y recuperación sin clave quedan fuera de la primera entrega. Requieren confirmación del CO antes de tratarse como alcance aprobado.
- Umbral de archivo único (H-14): **64 MiB (Nivel 2)**. Valor documentado desde Fase 2 y expuesto en la opción 09; se mantiene como límite de seguridad mientras no haya medición de rendimiento (RNF-12 lo deja pendiente) ni aprobación criptográfica para streaming. Por encima se rechaza con mensaje explícito; no se habilita ninguna forma de streaming.
- Limitación conocida de permisos en Windows (H-10/H-02): en la primera entrega (macOS) los archivos de clave se crean con modo 0600 desde la creación y un fallo de chmod aborta la operación. En Windows `os.chmod` no establece una ACL de solo propietario y `is_restricted` devuelve `False`: no se afirma conformidad con RF-16 en ese sistema. Documentar al usuario en la guía de instalación (Technical Writer) y reevaluar en la entrega multiplataforma.
