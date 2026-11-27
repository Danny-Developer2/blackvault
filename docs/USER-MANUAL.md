# BLACKVAULT — Manual de usuario

Manual de uso de BLACKVAULT 1.1.0 desde la CLI. Antes de empezar, instale el entorno siguiendo `docs/INSTALL.md` y arranque con:

```bash
cd <HOME>/Desktop/BlackVault
PYTHONPATH=src .venv/bin/python -m blackvault
```

Todas las opciones se seleccionan escribiendo su número de dos dígitos y pulsando Enter. Se supone que las claves ya existen en el almacén o se generan cuando la opción lo permite.

El menú vigente contiene las opciones `00`-`11`. Las opciones `[10] Encrypt Folder` y `[11] Decrypt Folder` pertenecen al incremento v1.1 (decisión v1.1-4) y **están disponibles**: el streaming y el formato `.bvault` están implementados, aprobados y activados (`STREAMING_APPROVED = True`; `docs/reviews/V11-SEC-FINAL-CLOSURE.md`). El directorio real de fotos ya fue cifrado y verificado (`docs/evidence/V11-REAL-FOLDER.md`): contenedor `.bvault`, 708/708 archivos, árbol y hash idénticos.

## Selección de claves

Las opciones `[01]`, `[02]`, `[06]` y `[05]` muestran primero las claves disponibles con su `key_id`, algoritmo y fecha. Después piden `ID de clave`:

- Si se introduce un `key_id`, se usa esa clave del almacén.
- En `[01]`, pulsar Enter sin escribir genera una clave nueva y la guarda.
- En `[02]` y `[06]`, si solo hay una clave, pulsar Enter la selecciona.
- En `[05]` no se permite generar: hay que elegir una clave existente.

## Receta 1 — Generar una clave

1. Elija `[03] Generate Encryption Key`.
2. El sistema genera 32 bytes aleatorios, los guarda en el almacén y muestra:
   - `Clave de 256 bits generada. ID: <key_id>`;
   - la advertencia de exposición;
   - `Clave Base64 (respaldo manual): <base64>`;
   - `Creada: <fecha> · AES-256-GCM · v1`.
3. **Antes de copiar la clave**, lea la advertencia: mostrarla puede exponerla a personas con acceso a la terminal o a su historial. Cópiela a un almacén seguro y no la comparta.
4. Guarde un respaldo con la receta 5. La clave mostrada en `[03]` es Base64 **sin** `key_id`; para importarla después necesitará también el `key_id` indicado.

## Receta 2 — Cifrar un archivo

1. Elija `[01] Encrypt File`.
2. Introduzca `Ruta del archivo a cifrar`.
3. Seleccione un `key_id` o pulse Enter para generar una clave nueva.
4. Lea la advertencia previa: el archivo original no se modifica ni se elimina.
5. Confirme `¿Continuar con el cifrado?` escribiendo `s`.
6. El sistema cifra con AES-256-GCM y crea `<archivo>.bvault` v2 (streaming, `kind = 0x01`). Muestra `Cifrado completado: <ruta>` y el `ID de clave asociado`.
7. Anote el `key_id`: será necesario para descifrar y verificar.
8. Si el destino ya existe, se le preguntará `El destino ya existe. ¿Sobrescribirlo explícitamente?`. Sin confirmación, el archivo existente se conserva.

El original permanece intacto. Desde v1.2, `[01]` usa streaming para CUALQUIER tipo de archivo (ISO, ZIP, HEIC, MP4, binarios) de hasta **8 GiB**; no hay detección por contenido ni filtro por extensión. `.enc` queda reservado a archivos v1 antiguos, que siguen en solo lectura. Por encima de 8 GiB se muestra «Formato o cota no soportada» (cota explícita, no un mensaje de espacio). Si no hay disco suficiente se muestra «Espacio insuficiente: …» con los bytes requeridos, los libres, el factor y la acción sugerida; no se crea ningún temporal.

**Factor de espacio:** antes de cifrar se exige `factor × tamaño + 64 MiB` libres. El factor por defecto es 2.0 y se puede bajar hasta 1.0 con `BLACKVAULT_SPACE_FACTOR`. Valores <1.0 se rechazan. Reducir el margen aumenta el riesgo de fallo a mitad de operación: el sobrecoste del contenedor es pequeño, pero una escritura mayor a lo estimado puede agotar el disco. Ni con 1.0 se puede cifrar un volumen mayor que el espacio real disponible.

## Receta 3 — Descifrar un archivo

1. Elija `[02] Decrypt File`.
2. Introduzca `Ruta del archivo .enc v1 o contenedor .bvault v2 a descifrar`.
3. Seleccione el `key_id` correcto (debe coincidir con el de la cabecera).
4. El sistema verifica la etiqueta de autenticidad antes de escribir la salida y muestra `Descifrado verificado: <ruta>`.
5. La salida de v1 es `<archivo>.dec`; la de un individual v2 es `<archivo>_file.dec`; la de una carpeta v2 es `<nombre>_restored` (opción `[11]`). Si la clave es incorrecta o el archivo fue manipulado o truncado, aparece el mensaje uniforme «Clave incorrecta o archivo manipulado; verificación fallida, no se generó salida» y **no se crea ningún archivo de salida**.
6. Si el destino existe, se solicita confirmación explícita antes de sobrescribirlo.

No interrumpa la operación: la salida se escribe en un archivo temporal y solo se promueve a definitivo tras verificar la autenticidad.

## Receta 4 — Verificar un archivo cifrado y consultar información

**Verificar sin descifrar (`[06]`):**

1. Elija `[06] Verify Encrypted File`.
2. Introduzca la ruta `.enc` o `.bvault` y seleccione el `key_id`.
3. Si es correcto, aparece `Integridad y autenticidad verificadas.` junto con `Formato v1 · AES-256-GCM · ID de clave: <key_id>`. No se entrega contenido descifrado. La opción también verifica contenedores `.bvault` v2 (`Integridad y autenticidad verificadas (v2)`), comprobando todos los chunks y el registro de cierre antes de reportar éxito (`docs/reviews/V11-CODE-REVERIFY.md` H-1).

**Información del archivo (`[07]`):**

1. Elija `[07] File Information` e introduzca la ruta `.enc` o `.bvault`.
2. El panel `ENCRYPTED FILE INFO` muestra metadatos. Para un `.bvault`, `[07]` no recibe clave: los campos aparecen con `autenticidad: sin verificar` y `confiable: False`. No se presenta integridad comprobada sin verificación; use `[06]` con la clave para autenticar todas las etiquetas y el commit. No se descifra contenido ni se revela la clave.

**Información de claves (`[08]`):**

1. Elija `[08] Key Information`.
2. Pulse Enter para listar todas, o introduzca un `key_id` para ver el panel `KEY INFO (sin material secreto)` con `created_at`, `algorithm: AES-256-GCM` y `version: 1`.

## Receta 5 — Exportar y respaldar una clave

1. Elija `[05] Export / Backup Key`.
2. Seleccione la clave existente.
3. Introduzca `Ruta de destino del respaldo`.
4. Lea la advertencia: el respaldo contiene material de clave en Base64; perderlo implica no poder recuperar los archivos.
5. Se escribe un sobre JSON con `format`, `key_id`, `created_at`, `algorithm`, `version` y `key_b64`.

Guarde ese archivo en un medio seguro, con permisos restrictivos, y no lo comparta ni lo envíe a servicios en la nube. Véase `docs/KEY-BACKUP-RECOVERY.md`.

## Receta 6 — Importar una clave o un respaldo

1. Elija `[04] Import Encryption Key`.
2. En `Ruta del respaldo o clave en Base64`, introduzca una de estas opciones:
   - la ruta de un sobre JSON exportado con `[05]`;
   - el texto `id:base64`, con el `key_id` original en hexadecimal seguido de dos puntos y la clave en Base64;
   - Base64 literal: **debe facilitarse también el `key_id` original**, porque sin él la importación no puede asociar la clave con los archivos ya cifrados.
3. Si todo es válido, aparece `Clave importada y validada. ID: <key_id>`.
4. Compruebe con `[08]` que el `key_id` coincida con el de sus archivos.
5. El Base64 se valida de forma estricta: solo caracteres canónicos y 32 bytes exactos.

**Importante (H-01, corregido).** Importar Base64 literal sin el `key_id` original asignaba un identificador nuevo y hacía indecriptibles los archivos anteriores. Desde el ciclo 1 se admite `id:base64` y el Base64 literal exige el ID original; véase `docs/KEY-BACKUP-RECOVERY.md` y `docs/reviews/CODE-REVIEW-CYCLE1.md`.

## Receta 7 — Consultar la configuración de seguridad

1. Elija `[09] Security Configuration`.
2. El panel muestra el almacén de claves y su estado, el algoritmo, la versión del formato, el límite de 64 MiB y el estado de dos funcionalidades:
   - `Derivación desde contraseña (Argon2id): NO DISPONIBLE EN V1 hasta decisión del CO (decisión 3)`;
   - `Modo streaming: ACTIVADO (v1.1 · cierre de Seguridad 2026-11-27)`.

El streaming quedó **implementado, aprobado y activado**: `STREAMING_APPROVED = True` (`src/blackvault/config/settings.py:22`; `docs/reviews/V11-SEC-FINAL-CLOSURE.md`). Las opciones `[10]` y `[11]` están activas. Argon2id sigue sin habilitarse en v1.1 (decisión 3).

## Receta 8 — Salir

Elija `[00] Exit`. Aparece `Sesión finalizada. BLACKVAULT.` y el proceso termina con código 0. `0` (un solo dígito) no es una opción válida y genera un error controlado; use siempre `00`.

## Receta 9 — Operaciones de carpeta (v1.1; disponibles)

Las opciones `[10] Encrypt Folder` y `[11] Decrypt Folder` conservan el contrato de `00`-`09` y **están disponibles** en el producto activado. El producto genera y lee contenedores `.bvault`. Flujo de uso:

1. **`[10] Encrypt Folder`**: indicar el directorio, la clave y la ruta de salida. Se muestra una advertencia previa con el número de archivos, el tamaño total estimado y la política de instantánea; se requiere confirmación explícita.
2. Se enumera el árbol y se toma una **instantánea** de cada archivo (ruta relativa, tamaño, `mtime_ns` e, si está disponible, `device`/`inode`). Antes de leer cada archivo se vuelve a comprobar su estado: si desapareció, se renombró o se modificó, la operación **aborta sin salida** con el mensaje uniforme de autenticidad.
3. Se rechazan los **enlaces simbólicos** y los tipos de archivo no regulares **en carpetas** (`[10]`/`[11]`); **no se conservan metadatos del sistema de archivos** (permisos, propietario, fechas). En cambio, en **archivos individuales** (`[01]`/`[02]`) la ruta se resuelve con `resolve(strict=True)` y `is_file()`: un enlace simbólico que apunta a un archivo regular **se acepta y se cifra por su destino**. Esto no es un filtro por tipo de contenido. Los archivos añadidos después de enumerar quedan fuera, con advertencia previa.
4. Se comprueba espacio libre de ≈2× el volumen más margen antes de crear temporales (fallo cerrado si la comprobación falla); la salida es un **contenedor único `.bvault`** con cabecera v2 de 78 bytes y manifiesto cifrado en el flujo de chunks. Nombres, rutas y estructura no viajan en claro.
5. **`[11] Decrypt Folder`**: verifica cada chunk y el registro de cierre, escribe en un directorio de preparación y promueve el árbol solo si el **destino no existe**. Si existe, la operación se rechaza por defecto; solo con confirmación explícita se admite una vía de respaldo no atómica, con la ventana de riesgo documentada.
6. Ante clave incorrecta, manipulación, truncado, reordenamiento, duplicación, commit inválido o cambio concurrente de fuentes se muestra siempre el **mismo mensaje uniforme**: «clave incorrecta o archivo manipulado». Los errores de formato o cota usan un mensaje operativo distinto, sin secretos.

El formato y sus criterios están descritos en `README.md` §7.1 y en `docs/spec/BLACKVAULT-V1.1-SPEC.md`; la implementación y su cierre en `docs/reviews/V11-CODE-REVERIFY.md` y `docs/reviews/V11-SEC-FINAL-CLOSURE.md`. La publicación del incremento en GitHub exige autorización expresa del CO.

## Buenos hábitos y advertencias

- Haga una copia de seguridad de cada clave en cuanto la genere; sin respaldo, el contenido cifrado es irrecuperable.
- No muestre claves en pantallas compartidas ni las pegue en chats, tickets o servicios externos.
- No almacene claves en logs, reportes ni configuración; la herramienta redacta los campos sensibles del registro seguro.
- Verifique con `[06]` antes de confiar en un archivo recibido o recuperado de una copia.
- No comparta sus claves ni respaldos: el incremento v1.1 está activado, pero su publicación en GitHub requiere autorización expresa del CO y ningún log, reporte o mensaje debe contener secretos.

Para instalación, formato técnico y limitaciones, consulte `docs/INSTALL.md`, `README.md` y `docs/SECURITY-LIMITATIONS.md`.
