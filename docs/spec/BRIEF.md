# BLACKVAULT — Brief del CO (requisitos confirmados)

## 1. Objetivo
Herramienta profesional de ciberseguridad para cifrar y descifrar archivos, 100% terminal (CLI). Sin GUI, navegador ni aplicación web. Multiplataforma macOS/Linux/Windows mientras las dependencias lo permitan. Calidad de software profesional: robusta, segura, modular, mantenible, documentada y auditada de forma independiente.

## 2. Funciones
- Cifrar archivos individuales.
- Descifrar archivos previamente cifrados.
- Generar claves criptográficas seguras.
- Asociar claves con sus archivos cifrados.
- Exportar y respaldar claves.
- Validar integridad de archivos.
- Detectar claves incorrectas o archivos manipulados.
- Consultar información de archivos cifrados.
- Administrar claves de manera segura.

## 3. Identidad visual
Banner ASCII profesional con el nombre BLACKVAULT, tipografía ASCII estilizada, colores verde/cian/blanco/rojo para advertencias, panel de información de versión, estado del sistema, menús numerados, indicadores de progreso, mensajes de éxito/advertencia/error, separadores visuales y animaciones discretas. Limpio, moderno y profesional. Ejemplo conceptual entregado por el CO:

    ██████╗ ██╗      █████╗  ██████╗██╗  ██╗
    ██╔══██╗██║     ██╔══██╗██╔════╝██║ ██╔╝
    ██████╔╝██║     ███████║██║     █████╔╝
    ██╔══██╗██║     ██╔══██║██║     ██╔═██╗
    ██████╔╝███████╗██║  ██║╚██████╗██║  ██╗
    ╚═════╝ ╚══════╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝

             BLACKVAULT SECURITY TOOL
                 FILE ENCRYPTION SYSTEM

## 4. Menú principal
[01] Encrypt File, [02] Decrypt File, [03] Generate Encryption Key, [04] Import Encryption Key, [05] Export / Backup Key, [06] Verify Encrypted File, [07] File Information, [08] Key Information, [09] Security Configuration, [00] Exit. Cada opción con su propio módulo y validaciones.

## 5. Criptografía (mínimos)
- AES-256-GCM para cifrado autenticado.
- Claves generadas con generador seguro del sistema operativo.
- Nonce único y aleatorio en cada operación de cifrado.
- Derivar claves desde contraseñas únicamente si se habilita esa modalidad, con Argon2id o alternativa robusta aprobada por arquitectura.
- Nunca implementar algoritmos propios; usar bibliotecas reconocidas y mantenidas.
- Validar autenticidad e integridad antes de entregar el archivo descifrado.
- Rechazar claves incorrectas, archivos corruptos o manipulados.
- Versionado del formato de archivo cifrado.
- No almacenar contraseñas ni claves en logs.
- Clave aleatoria de 256 bits guardada en archivo independiente y mostrada en Base64 para respaldo manual.
- La clave debe poder recuperarse desde respaldo o importación. Si se pierde y no hay respaldo, explicar que el contenido no podrá recuperarse.

## 6. Flujo de cifrado
Seleccionar Encrypt File; introducir ruta; validar existencia y accesibilidad; seleccionar o generar clave; mostrar advertencia antes de iniciar; cifrar; guardar con extensión .enc; guardar/exportar clave según decisión del usuario; mostrar resultado. No eliminar ni modificar el original. No sobrescribir archivos existentes sin autorización explícita.

## 7. Flujo de descifrado
Seleccionar Decrypt File; introducir ruta .enc; seleccionar o importar clave; validar formato e integridad; descifrar; guardar archivo recuperado; verificar terminación correcta. Si la clave es incorrecta o el archivo fue manipulado, cancelar sin generar salida parcialmente descifrada.

## 8. Gestión de claves
Generación segura, importación/exportación, identificador único de clave, fecha de creación, algoritmo y versión, validación de formato, respaldo, advertencias sobre pérdida o exposición, permisos restrictivos en archivos de clave. No guardar claves en texto plano en logs, reportes ni configuración. No transmitir claves a servicios externos. Advertir que mostrar una clave en pantalla puede exponerla a personas con acceso a la terminal o su historial.

## 9. Arquitectura
Modular y profesional. Separar como mínimo: CLI/interfaz de terminal, core criptográfico, gestión de claves, gestión de archivos, validación e integridad, configuración, manejo de errores, logging seguro, pruebas y documentación. La CLI nunca implementa operaciones criptográficas directamente: consume servicios del núcleo. El CTO propone la estructura antes de implementar.

## 10. Amenazas y manejo de archivos
Archivos manipulados, claves incorrectas, archivos truncados, rutas inválidas, archivos de gran tamaño, interrupciones durante el cifrado, colisiones de nombres, sobrescritura accidental, exposición de claves, archivos de salida incompletos. Escritura segura mediante archivos temporales y renombrado atómico cuando sea posible. Para archivos grandes, procesamiento por bloques solo con un formato autenticado adecuado, definido y sometido a revisión criptográfica; no improvisar AES-GCM por bloques.

## 11. Gobernanza y restricciones
- Proceso del Departamento de Ingeniería (17 perfiles) aplicado desde Fase 1.
- No modificar archivos fuera del directorio autorizado del proyecto.
- No instalar dependencias globales sin autorización; usar entorno virtual.
- No publicar claves, secretos ni archivos sensibles en GitHub.
- No realizar acciones irreversibles sin aprobación.
- No modificar alcance aprobado sin justificación.
- No aprobar el propio trabajo.
- No afirmar que una prueba pasó si no existe evidencia.
- No desplegar ni publicar sin autorización del CO.
- Gemini solo como segunda opinión ante errores persistentes, no como sustituto del proceso.
- DETENERSE Y ESPERAR APROBACIÓN EXPLÍCITA ANTES DE ESCRIBIR O MODIFICAR CÓDIGO.

## 12. Entregables exigidos por el CO al cierre de Fase 1
1. Especificación de 22 secciones.
2. Arquitectura propuesta.
3. Estructura de directorios.
4. Selección justificada de bibliotecas.
5. Modelo de amenazas.
6. Estrategia de gestión de claves.
7. Plan de pruebas.
8. Riesgos identificados.
9. Estimación de fases y entregables.

## 13. Pruebas obligatorias (evidencia de QA)
1. Cifrado correcto. 2. Descifrado correcto. 3. Comparación de hash original vs recuperado. 4. Rechazo de clave incorrecta. 5. Detección de manipulación. 6. Detección de truncado. 7. Rutas inexistentes. 8. Archivos vacíos. 9. Archivos grandes. 10. Protección ante sobrescrituras. 11. Interrupciones. 12. No exposición de claves en logs. 13. Pruebas en SO soportados.

## 14. Criterios de aceptación
Funcionalidad completa por consola, interfaz profesional, cifrado/descifrado correctos, generación/guardado/importación/respaldo de claves, detección de manipulación y errores cripto, protección del original, manejo seguro de archivos grandes, pruebas automatizadas satisfactorias, aprobación de QA/Seguridad/Code Reviewer, documentación completa y ejecución desde entorno limpio siguiendo el README.

## 15. Estado verificado del entorno (2026-11-27)
- No existía directorio previo de BLACKVAULT en Desktop ni proyectos-web (búsqueda con find y comprobación de rutas). No hay código que analizar.
- Docker Desktop iniciado; servicios del departamento en ejecución: n8n (5678), brain-service (8001), ollama (11434, modelo llama3.2:3b), health checks HTTP 200.
- Delegación de subagents reparada: modelo del enrutamiento principal cambiado de `meituan/longcat-2.5:free` (retirado, HTTP 404) a `tencent/hy4-flash:free`; prueba mínima de subagent devolvió OK.
