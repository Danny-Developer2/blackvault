# BLACKVAULT

BLACKVAULT es una herramienta profesional de ciberseguridad para cifrar y descifrar archivos individuales, de interfaz exclusivamente de línea de comandos (CLI). La versión 1.0.0 emplea AES-256-GCM autenticado, genera y gestiona claves de 256 bits, valida la integridad antes de entregar contenido descifrado y conserva el archivo original sin modificarlo ni eliminarlo. No usa GUI, navegador ni servicios externos.

Este README reúne los nueve contenidos mínimos exigidos por CA-10 (`docs/spec/BLACKVAULT-SPEC.md` §18). Las versiones y los resultados de pruebas que se afirman aquí se citan a las actas del repositorio; no se presentan como una ejecución realizada al redactar este documento.

---

## 1. Requisitos previos y versión real del entorno

Entorno verificado: **macOS 15.8.2** (kernel Darwin 24.6.0, arquitectura x86_64). No se requieren servicios de red ni dependencias globales.

| Componente | Versión real verificada | Evidencia |
|---|---|---|
| Python | 3.14.9 | `docs/evidence/F2-VERIFICATION.md` §1-§2 y `docs/evidence/F3-TESTS.md` §2 |
| `cryptography` | 46.0.7 | `docs/evidence/F2-VERIFICATION.md` §3 y §5 |
| `rich` | 14.2.0 | `docs/evidence/F2-VERIFICATION.md` §3 |
| `pytest` | 8.4.2 | `docs/evidence/F2-VERIFICATION.md` §3 |
| `PyNaCl` | 1.6.2 | `docs/evidence/F2-VERIFICATION.md` §3 y §5 |
| `cffi` (transitiva) | 2.1.1 | `docs/evidence/F2-VERIFICATION.md` §3 y §4 |

Notas sobre el intérprete (`docs/evidence/F2-VERIFICATION.md` §1): `python3` en `PATH` corresponde a 3.15.2 y `/usr/bin/python3` a 3.9.6; **ninguno se usó**. Se empleó el toolchain gestionado por Hermes, Python 3.14.9, con wheels disponibles para todas las dependencias fijadas. La biblioteca seleccionada para AES-256-GCM es `cryptography` (API `AESGCM`), según el veredicto de `docs/evidence/F2-VERIFICATION.md` §5; `PyNaCl` queda como comparativa documentada porque su primitiva de alto nivel es XChaCha20-Poly1305 y su vía AES-GCM no es utilizable en este entorno.

No se instalan dependencias globales: todo ocurre dentro de `.venv/`, conforme a la gobernanza del BRIEF §11.

## 2. Creación del entorno virtual e instalación con versiones fijadas

Comandos reproducibles en el entorno verificado (idénticos a `docs/evidence/F2-VERIFICATION.md` §2-§3):

```bash
cd /Users/ing_juan/Desktop/BlackVault
BASE=$(find /Users/ing_juan/.hermes/tools -maxdepth 3 -type f -name 'python3.14' 2>/dev/null | grep -v '/venv/' | head -1)
"$BASE" -m venv .venv
.venv/bin/python -V
.venv/bin/python -m pip install --disable-pip-version-check \
  'cryptography==46.0.7' 'PyNaCl==1.6.2' 'pytest==8.4.2' 'rich==14.2.0'
```

Si `python3.14` está disponible en `PATH`, el comando equivalente es `python3.14 -m venv .venv`. La instalación registró `Successfully installed ...` con `pip 26.2.2` dentro del venv (`docs/evidence/F2-VERIFICATION.md` §2-§3). No se instaló `argon2-cffi` (Argon2id no se habilita en v1, decisión 3).

Verificación de las versiones instaladas:

```bash
.venv/bin/python -m pip show cryptography PyNaCl pytest rich | grep -E '^(Name|Version):'
```

`pyproject.toml` declara dependencias fijadas (`cryptography==46.0.7`, `rich==14.2.0`, `PyNaCl==1.6.2`) y `pytest==8.4.2` en el extra `dev` (H-03 corregido en el ciclo 1). La instalación reproducible puede hacerse con `pip install .` y, para desarrollo, `pip install '.[dev]'`; el comando `pip show` anterior sirve para confirmar las versiones realmente instaladas.

## 3. Comando de ejecución

```bash
cd /Users/ing_juan/Desktop/BlackVault
PYTHONPATH=src .venv/bin/python -m blackvault
```

`PYTHONPATH=src` es necesario: sin él se produce `No module named blackvault` (`docs/reviews/QA-REPORT.md` OBS-02). Para entornos sin soporte ANSI puede añadirse `NO_COLOR=1`. La opción `00` cierra la sesión imprimiendo `Sesión finalizada. BLACKVAULT.`; `0` no es una opción válida y muestra un error controlado (`docs/reviews/QA-REPORT.md` OBS-01).

## 4. Menú principal: diez opciones (00-09)

| Opción | Nombre | Función |
|---|---|---|
| `[01]` | Encrypt File | Pide la ruta del archivo, selecciona o genera una clave, muestra la advertencia previa y solicita confirmación antes de cifrar. Escribe `<archivo>.enc` sin modificar el original. Si el destino existe, exige autorización explícita para sobrescribirlo. |
| `[02]` | Decrypt File | Pide la ruta `.enc`, selecciona la clave, verifica la etiqueta y descifra. Si la clave es incorrecta o el archivo fue manipulado, cancela sin generar salida parcial. La sobrescritura requiere confirmación. |
| `[03]` | Generate Encryption Key | Genera una clave aleatoria de 256 bits con el RNG del sistema operativo, la guarda en el almacén y muestra el `key_id` y la clave en Base64 **precedidos de la advertencia de exposición**. |
| `[04]` | Import Encryption Key | Importa un sobre JSON de respaldo o una clave en Base64, con validación estricta de formato. Véase el apartado 5. |
| `[05]` | Export / Backup Key | Selecciona una clave, pide la ruta de destino, advierte del riesgo y exporta el sobre JSON con el material en Base64. |
| `[06]` | Verify Encrypted File | Verifica integridad y autenticidad sin entregar contenido descifrado; informa de la versión del formato y del `key_id` asociado. |
| `[07]` | File Information | Muestra metadatos del archivo cifrado (versión, longitud del plaintext, modo, entre otros) sin descifrar contenido ni revelar la clave. |
| `[08]` | Key Information | Lista los metadatos de las claves del almacén o muestra los de un `key_id` concreto: identificador, fecha de creación, algoritmo y versión. Nunca muestra material secreto. |
| `[09]` | Security Configuration | Muestra el almacén de claves, el algoritmo, la versión del formato, el límite de 64 MiB y el estado de Argon2id y del streaming. Argon2id figura como «no disponible en v1 hasta decisión del CO» (decisión 3). |
| `[00]` | Exit | Finaliza la sesión de ordenada. |

## 5. Flujo de generación, respaldo e importación de claves

**Generación.** Cada clave consta de 32 bytes aleatorios (`os.urandom`), un `key_id` único de 16 bytes y metadatos obligatorios: `key_id` (hexadecimal), `created_at` (UTC), `algorithm` (`AES-256-GCM`) y `version` (`1`). Se guarda en `~/.blackvault/keys/<key_id>.key`, con permisos objetivo `0600` en Unix. El almacén puede redirigirse con la variable de entorno `BLACKVAULT_KEYSTORE`.

**Formato de respaldo (obligatorio que incluya el identificador).** El sobre JSON exportado por la opción `[05]` es el formato recomendado:

```json
{
  "format": "blackvault-key",
  "key_id": "<32-caracteres-hexadecimales>",
  "created_at": "<ISO-8601 UTC>",
  "algorithm": "AES-256-GCM",
  "version": 1,
  "key_b64": "<Base64 de 32 bytes>"
}
```

Para un respaldo en texto plano se usa la forma **`id:base64`**, donde `id` es el `key_id` original en hexadecimal y `base64` el material de 32 bytes codificado:

```text
<key_id-hex>:<clave-en-base64>
```

Si se importa Base64 literal sin identificador, la herramienta pide el **`key_id` original** y rechaza la importación si no se facilita. El `key_id` es necesario porque viaja en la cabecera de cada archivo `.enc` y el descifrado y la verificación exigen igualdad con él. El hallazgo H-01 quedó corregido en el ciclo 1: se admite `id:base64` y el Base64 puro exige el ID original, con prueba real de ida y vuelta en `docs/evidence/F3-TESTS.md` §6.

**Importación.** Opción `[04]`: introduzca la ruta del sobre JSON, el texto `id:base64` o el Base64 literal acompañado del `key_id`. La validación exige Base64 canónico estricto y 32 bytes exactos (`src/blackvault/keys/codec.py`). Tras importar, confirme con `[08]` que el `key_id` mostrado coincide con el asociado al archivo cifrado.

**Asociación y recuperación.** El `key_id` viaja en la cabecera del `.enc`, nunca la clave. Con la clave correcta, `[02]` descifra y `[06]` verifica. Si la autenticación falla, el mensaje es genérico («clave incorrecta o archivo manipulado») y no se entrega salida.

## 6. Advertencias de pérdida y exposición

- **Pérdida irrecuperable.** Si se pierde la clave y no existe respaldo, el contenido cifrado no podrá recuperarse. BLACKVAULT no transmite claves a servicios externos ni realiza copias automáticas en la nube.
- **Exposición en pantalla e historial.** Mostrar una clave puede exponerla a personas con acceso a la terminal o a su historial y desplazamiento. La opción `[03]` emite la advertencia **antes** de mostrar el Base64 y la opción `[05]` antes de exportar; este disparo en el momento correcto fue verificado como CA-12 en `docs/reviews/QA-REPORT.md` §4.
- No pegue material de clave en conversaciones, tickets ni servicios en línea. Guarde el respaldo en un medio seguro y restrinja sus permisos. La prueba 12 confirmó que el material de clave no aparece en `logs/blackvault.log` (`docs/reviews/QA-REPORT.md` §3, QA-12).

## 7. Formato `.enc` v1

Un archivo cifrado se compone de una **cabecera canónica de 57 bytes**, el ciphertext y la etiqueta de autenticación. Todos los campos son big-endian.

| Desplazamiento | Campo | Tamaño | Valor en v1 |
|---|---|---|---|
| 0-7 | Magic | 8 B | `BLACKVLT` |
| 8-9 | Versión de formato | 2 B | `1` |
| 10 | Suite | 1 B | `0x01` (AES-256-GCM) |
| 11 | Flags | 1 B | `0x00` (operación única) |
| 12-27 | `key_id` | 16 B | identificador aleatorio de la clave |
| 28 | `nonce_len` | 1 B | `12` |
| 29-40 | Nonce | 12 B | aleatorio, nuevo en cada operación |
| 41-44 | `header_len` | 4 B | `57` |
| 45-52 | `plaintext_len` | 8 B | longitud del plaintext |
| 53-56 | `metadata_len` | 4 B | `0` (sin metadatos en v1) |

Cuerpo: `ciphertext` de `plaintext_len` bytes + **etiqueta GCM de 16 bytes**. Tamaño total = `57 + plaintext_len + 16` (un archivo vacío produce 73 bytes). La verificación real de un caso de 4096 B dio `enc_size = 4169 = 57 + 4096 + 16` (`docs/reviews/QA-REPORT.md` §3, QA-01; prueba 8 en QA-08).

Criptografía y autenticación: AES-256-GCM con clave de 32 bytes y nonce aleatorio de 12 bytes generado por el RNG del SO para cada operación. Los **57 bytes exactos de la cabecera leída** se usan como datos adicionales autenticados (AAD), de modo que cualquier cambio en versión, `key_id`, nonce o longitudes provoca fallo de autenticación. La clave nunca viaja dentro del archivo cifrado. Una versión de formato no soportada se rechaza explícitamente, sin degradación silenciosa (CA-14). Diseño y evidencia: `docs/reviews/CTO-ARCHITECTURE.md` §6, `docs/evidence/F2-VERIFICATION.md` §4 y `docs/reviews/CODE-REVIEW.md` §3.

Límite: archivos de hasta **64 MiB** en modo de operación única; por encima se rechazan con un mensaje que indica que el modo streaming está pendiente de revisión criptográfica (decisión 5).

## 8. Ejecución de pruebas y lectura de la evidencia

```bash
cd /Users/ing_juan/Desktop/BlackVault
PYTHONPATH=src .venv/bin/python -m pytest
```

Resultado FINAL, vuelto a ejecutar por el orquestador tras el ciclo 2: **55 recolectadas, 53 pasadas, 0 fallidas, 2 omitidas** (`53 passed, 2 skipped`, `docs/evidence/F3-TESTS.md` §7). La auditoría inicial de QA registró `34 passed, 2 skipped` y el ciclo 1 `49 passed, 2 skipped`; el aumento se debe a las pruebas añadidas en las correcciones. Los dos SKIP siguen siendo `tests/unit/test_streaming.py:11` y `:16`, con motivo «pendiente de aprobación de Seguridad».

Evidencia para su lectura:

- `docs/evidence/F3-TESTS.md` — comando literal, versiones reales, salida de pytest y cobertura caso por caso.
- `docs/reviews/QA-REPORT.md` — batería independiente de 13 pruebas, 10 escenarios de CLI y verificaciones V-01 a V-07; veredicto **APROBADO CON CONDICIONES**.
- `docs/evidence/F2-VERIFICATION.md` — verificación real de bibliotecas y veredicto de selección de `cryptography`.
- `docs/reviews/SEC-FORMAT-REVIEW.md` — revisión criptográfica; streaming bloqueado.

## 9. Limitaciones conocidas y decisiones abiertas

- **Streaming bloqueado por Seguridad.** El dictamen de `docs/reviews/SEC-FORMAT-REVIEW.md` es **APROBADO CON CONDICIONES** y su decisión operativa es «streaming NO PUEDE implementarse todavía» (12 hallazgos F-01 a F-12, condiciones C-01 a C-08). `core/streaming.py` permanece sin funcionalidad. Por ello el límite práctico es de 64 MiB, CA-07 no se da por superado en modalidad por bloques y las dos pruebas de streaming están en SKIP (`docs/reviews/QA-REPORT.md` OBS-03).
- **Argon2id no disponible en v1.** Decisión 3 del CO; la API existe en `cryptography` 46.0.7 pero permanece deshabilitada y no se instaló `argon2-cffi` (`docs/evidence/F2-VERIFICATION.md` §4). La opción `[09]` lo informa.
- **Primera entrega macOS con núcleo portable.** Linux y Windows quedan para una entrega posterior (decisión 2, `DECISIONS.md` §23). La batería se ejecutó solo en macOS; `docs/reviews/QA-REPORT.md` QA-13b marca Linux y Windows como BLOQUEADOS y no afirma cobertura multiplataforma.
- **ACL de Windows pendiente.** En Windows no se establece una ACL de solo propietario y `is_restricted` devuelve `False` (hallazgo H-10 de `docs/reviews/CODE-REVIEW.md`). No es bloqueante mientras la entrega sea macOS, pero debe documentarse y resolverse antes de soportar Windows.
- **Respaldo Base64 literal.** H-01 corregido en el ciclo 1: se admite `id:base64` y el Base64 puro exige el ID original; véase el apartado 5 y `docs/KEY-BACKUP-RECOVERY.md`.
- **Dependencias fijadas en el manifest.** `pyproject.toml` declara `cryptography==46.0.7`, `rich==14.2.0`, `PyNaCl==1.6.2` y `pytest==8.4.2` en el extra `dev` (H-03 corregido en ciclo 1).
- **Puertos Docker en `0.0.0.0`.** n8n (5678), brain-service (8001) y ollama (11434) se publican en todas las interfaces. Es un riesgo de **infraestructura del departamento**, no parte del producto; se reporta en `DECISIONS.md` §28 y `docs/spec/BLACKVAULT-SPEC.md` §16. No se ha autorizado recrear los contenedores.

El estado completo de hallazgos y su documentación está en `docs/SECURITY-LIMITATIONS.md`.

## Gobernanza

No se publicará ni se realizará commit o push sin autorización explícita del CO. No se escribirán ni modificarán archivos fuera del directorio autorizado del proyecto, no se instalarán dependencias globales, no se publicarán claves ni secretos, no se aprobará el propio trabajo y no se afirmará que una prueba pasó sin evidencia citada. La puerta F1-05 y las aprobaciones de QA, Seguridad y Code Reviewer siguen rigiendo según `DECISIONS.md`, `BLOCKERS.md` y `docs/reviews/CODE-REVIEW.md` §5.

## Documentación adicional

- `docs/INSTALL.md` — instalación desde entorno limpio.
- `docs/USER-MANUAL.md` — manual de usuario con recetas paso a paso.
- `docs/ARCHITECTURE.md` — capas, dependencias y estructura de directorios.
- `docs/KEY-BACKUP-RECOVERY.md` — respaldo y recuperación de claves.
- `docs/SECURITY-LIMITATIONS.md` — limitaciones y estado de hallazgos.
- `CHANGELOG.md` — versión y estado.
