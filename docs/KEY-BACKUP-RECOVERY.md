# BLACKVAULT — Respaldo y recuperación de claves

Guía operativa para respaldar, importar y recuperar claves de BLACKVAULT 1.0.0. Incluye el formato de respaldo con identificador y las advertencias exigidas por la gobernanza. La pérdida de una clave sin respaldo implica la pérdida irreversible de los archivos cifrados con ella.

## 1. Qué constituye una clave

Una clave BLACKVAULT consta de:

| Elemento | Valor | Secreto |
|---|---|---|
| Material de clave | 32 bytes aleatorios del RNG del SO | **Sí** |
| `key_id` | 16 bytes aleatorios, representado en hexadecimal (32 caracteres) | No |
| `created_at` | Fecha de creación en UTC (ISO-8601) | No |
| `algorithm` | `AES-256-GCM` | No |
| `version` | `1` | No |

El `key_id` viaja en la cabecera del archivo `.enc` y permite asociar clave y archivo sin revelar la clave. Tanto el descifrado como la verificación exigen que el `key_id` de la clave seleccionada coincida con el de la cabecera.

Almacén por defecto: `~/.blackvault/keys/<key_id-hex>.key`, con permisos objetivo `0600` en Unix. Puede redirigirse mediante `BLACKVAULT_KEYSTORE`. Los archivos del almacén contienen el material en Base64 y no deben publicarse ni compartirse.

## 2. Formato de respaldo con identificador

### 2.1 Sobre JSON (recomendado)

Es el formato que escribe la opción `[05] Export / Backup Key`:

```json
{
  "format": "blackvault-key",
  "key_id": "<32 caracteres hexadecimales>",
  "created_at": "<ISO-8601 UTC>",
  "algorithm": "AES-256-GCM",
  "version": 1,
  "key_b64": "<Base64 canónico de 32 bytes>"
}
```

El campo `format` debe ser exactamente `blackvault-key`. La importación valida que `algorithm` sea `AES-256-GCM`, que `version` sea `1` y que el `key_id` tenga 16 bytes once decodificado desde hexadecimal. Este sobre **incluye el identificador**, por lo que es la forma más segura de respaldo.

### 2.2 Formato `id:base64` para respaldo en texto

Cuando se guarde solo el material en Base64 (por ejemplo, el que muestra la opción `[03]`), se debe acompañar del identificador:

```text
<key_id-hex>:<clave-en-base64>
```

Ejemplo con valores ficticios y no reales:

```text
<key_id-hex>:<BASE64_DE_32_BYTES>
```

El `key_id` original también puede anotarse por separado y facilidarse al importar. La regla es invariable: **toda importación debe poder asociarse a un `key_id` conocido**. Si se admite Base64 literal sin ID, la herramienta debe pedir el ID original y rechazar la importación si no se aporta.

### 2.3 Estado de H-01

El hallazgo H-01 de `docs/reviews/CODE-REVIEW.md` describía que la importación de Base64 literal sin sobre JSON generaba un `key_id` nuevo, de modo que los archivos cifrados anteriormente dejaban de ser recuperables. **Corregido en el ciclo 1 y verificado con evidencia** (`docs/evidence/F3-TESTS.md` §6): se admite `id:base64` y el Base64 puro exige el ID original. Como medida de seguridad, siga manteniendo el `key_id` anotado:

- use preferentemente el sobre JSON de la opción `[05]`;
- si guardó Base64 literal, conserve también el `key_id` que mostró la opción `[03]` y facilítelo al importar;
- después de importar, compruebe el `key_id` con `[08]` antes de intentar descifrar.

## 3. Procedimiento de respaldo

1. Arrancar la CLI: `PYTHONPATH=src .venv/bin/python -m blackvault`.
2. Elegir `[05] Export / Backup Key`.
3. Seleccionar la clave de la lista introduciendo su `key_id`.
4. Introducir la ruta de destino del respaldo.
5. Atender la advertencia: el respaldo contiene material de clave en Base64; perderlo implica no poder recuperar los archivos.
6. Verificar que el archivo generado contiene `format`, `key_id`, `created_at`, `algorithm`, `version` y `key_b64`.
7. Guardar el respaldo en un medio seguro, con permisos restrictivos. No copiarlo a la nube ni enviarlo por servicios externos.

Si se anota manualmente el Base64 de la opción `[03]`, añadir siempre el `key_id` con el formato `id:base64`. No pegar la cadena en chats, correos ni tickets.

## 4. Procedimiento de recuperación

1. **Verificar el entorno**: instalar según `docs/INSTALL.md` y arrancar con `PYTHONPATH=src .venv/bin/python -m blackvault`.
2. **Importar**: elegir `[04] Import Encryption Key` e introducir, en `Ruta del respaldo o clave en Base64`:
   - la ruta del sobre JSON, o
   - el texto `id:base64`, o
   - el Base64 literal acompañado del `key_id` original.
3. **Confirmar la importación**: debe aparecer `Clave importada y validada. ID: <key_id>`.
4. **Comprobar el identificador**: elegir `[08] Key Information` y confirmar que el `key_id` listado coincide con el `ID de clave asociado` que mostró el cifrado o con el `ID de clave` que informa `[06]` sobre el archivo `.enc`.
5. **Verificar el archivo**: elegir `[06] Verify Encrypted File` sobre el `.enc` con esa clave. Solo si la verificación es correcta, proceder.
6. **Descifrar**: elegir `[02] Decrypt File`, introducir la ruta `.enc` y seleccionar el mismo `key_id`. El resultado se escribe solo después de validar la etiqueta.
7. **Validar el resultado**: comparar el hash del archivo recuperado con el del original si se conserva. La prueba 3 del acta `docs/evidence/F3-TESTS.md` registró coincidencia de hashes SHA-256 (CA-03).

## 5. Fallos habituales

| Síntoma | Causa probable | Acción |
|---|---|---|
| `Clave incorrecta o archivo manipulado; verificación fallida, no se generó salida.` | El `key_id` importado no coincide con el de la cabecera, la clave es distinta o el contenido fue alterado; el mensaje es intencionalmente genérico. | Comprobar el `key_id` con `[08]`; reimportar con el sobre JSON o con `id:base64`; verificar integridad del `.enc`. |
| `Versión de formato no soportada (2); se requiere la versión 1.` | El archivo no corresponde a v1. | No se degrada automáticamente (CA-14): usar un entorno que soporte esa versión. |
| Truncamiento o manipulación del `.enc` | El archivo fue recortado o alterado; se informa con el mismo mensaje genérico de autenticación. | Recuperar una copia íntegra del `.enc`. No hay reparación sin clave y datos completos. |
| `ID de clave` no encontrado | El respaldo se importó en un almacén distinto o el ID es erróneo. | `BLACKVAULT_KEYSTORE` debe apuntar al almacén correcto; listar con `[08]`. |
| No se genera archivo de salida | Comportamiento correcto ante fallo de autenticidad. | No forzar la operación; revisar clave e integridad. |

## 6. Advertencias y gobernanza

- **Irrecuperabilidad:** sin clave o sin respaldo, el contenido no puede recuperarse. BLACKVAULT no ofrece recuperación sin clave y no envía claves a servicios externos.
- **Exposición:** mostrar una clave en pantalla puede exponerla a personas con acceso a la terminal o a su historial. La opción `[03]` advierte antes de mostrarla; no comparta el respaldo.
- **Logs y configuración:** el material de clave no debe aparecer en logs, reportes ni configuración. La prueba 12 verificó su ausencia en `logs/blackvault.log` (`docs/reviews/QA-REPORT.md` QA-12).
- **Duplicados y sobrescritura:** desde el ciclo 1, importar un `key_id` ya presente no reemplaza el archivo sin confirmación explícita (H-04 corregido); la exportación a una ruta existente tampoco sobrescribe sin confirmación (S-01). conserve versiones anteriores del respaldo hasta verificar la recuperación.
- **Windows:** no se establece una ACL de solo propietario (hallazgo H-10); la primera entrega es macOS, por lo que la recuperación en Windows requiere tomar precauciones adicionales con los permisos del archivo.
- No publique claves ni respaldos en GitHub, no haga commit ni push sin autorización del CO y no modifique archivos fuera del directorio autorizado del proyecto.
