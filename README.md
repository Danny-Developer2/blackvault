# BLACKVAULT

BLACKVAULT es una herramienta profesional de ciberseguridad para cifrar y descifrar archivos individuales y carpetas, de interfaz exclusivamente de línea de comandos (CLI). La versión 1.1.0 emplea AES-256-GCM autenticado, genera y gestiona claves de 256 bits, valida la integridad antes de entregar contenido descifrado y conserva el original sin modificarlo ni eliminarlo. La v1.1 añade el **streaming autenticado** y el **cifrado de carpetas** en un contenedor `.bvault`, aprobados y activados (`STREAMING_APPROVED = True`). No usa GUI, navegador ni servicios externos.

Este README reúne los nueve contenidos mínimos exigidos por CA-10 (`docs/spec/BLACKVAULT-SPEC.md` §18). Las versiones y los resultados de pruebas que se afirman aquí se citan a las actas del repositorio; no se presentan como una ejecución realizada al redactar este documento.

---

## Estado del incremento v1.1 (implementado, aprobado y activado)

El incremento v1.1 —streaming autenticado y cifrado de carpetas— está **implementado, aprobado y activado**. Seguridad emitió **CONDICIONES CERRADAS CON OBSERVACIONES** y **ACTIVACIÓN DE STREAMING AUTORIZADA** en `docs/reviews/V11-SEC-FINAL-CLOSURE.md` (2026-11-27): 5/5 hallazgos (F-03, F-04, F-05, F-07, F-12) y 8/8 condiciones (C-01, C-03..C-08; C-02 ya cerrada) quedaron **CERRADAS**, con observaciones no bloqueantes (residuales **P-34, P-38, R-1..R-3**). QA dictaminó **APROBADO 13/13** (`docs/reviews/V11-QA-REVERIFY.md` §5) y Code Review **APROBADO** (`docs/reviews/V11-CODE-REVERIFY.md` §1).

En consecuencia `STREAMING_APPROVED = True` (`src/blackvault/config/settings.py:22`), las opciones `[10] Encrypt Folder` y `[11] Decrypt Folder` están disponibles y el formato `.bvault` es operativo. La evidencia citada acredita: `cryptography` 46.0.7 y HKDF-Expand verificados (`docs/evidence/V11-F2-VERIFICATION.md` §1-§5 y `docs/evidence/V11-F3-TESTS.md` §7), crecimiento de RSS **plano/no lineal** (`docs/reviews/V11-QA-REVERIFY.md` R-10/R-11: 45,5 MiB con 1,3 GiB, por debajo del umbral de 68 MiB), contador global con presupuesto de **2^32** invocaciones AES-GCM por clave (`V11-SEC-FINAL-CLOSURE.md` §2.1) y compatibilidad `.enc` v1 / `.bvault` v2 **sin degradación ni auto-conversión** (`docs/evidence/V11-F3-TESTS.md` §4 y §7).

El estado **auditado** fue de `113 passed, 2 skipped` (`docs/evidence/V11-F3-TESTS.md` §7.2, `docs/reviews/V11-QA-REVERIFY.md` R-01, `docs/reviews/V11-CODE-REVERIFY.md` §4); tras la activación, los dos SKIP se convirtieron en pruebas activas y el estado informado del producto es **115 pruebas, 0 SKIP**. **El directorio real de fotos ya fue cifrado y verificado** (`docs/evidence/V11-REAL-FOLDER.md`): contenedor `.bvault`, 708/708 archivos, árbol y hash idénticos. La publicación en GitHub del incremento sigue exigiendo autorización expresa del CO (decisión v1.1-7). El detalle está en §7.1 y §9.

---

## Estado del incremento v1.2 (FASE 3 implementada, sin auditoría independiente)

El incremento v1.2 extiende el pipeline v2 aprobado a `[01] Encrypt File` y `[02] Decrypt File`: archivos individuales de **cualquier tipo** hasta **8 GiB** (cota `STREAM_MAX_FILE_SIZE`, conservando `BLACKVAULT_STREAM_MAX_FILE_SIZE`) se cifran/descifran por chunks, sin acumular el payload en memoria y con promoción atómica solo tras verificar todos los tags y el commit. El individual v2 usa **`.bvault`** (`kind = 0x01`); `.enc` queda reservado a v1 y se lee sin degradación. Salidas: v1 `.enc` → `.dec`, v2 individual → `_file.dec`, v2 carpeta → `_restored`.

La guarda de espacio es **una sola implementación** (`files/space.py::ensure_free_space`) invocada por `[01]`, `[02]`, `[10]` y `[11]` antes de cualquier temporal: `free >= F × estimated + 64 MiB`, con `BLACKVAULT_SPACE_FACTOR` (default 2.0, mínimo 1.0; valores <1.0 se rechazan operativamente). **Reducir el factor disminuye el margen y aumenta el riesgo de fallo a mitad de operación**; ni con 1.0 se elude la física del disco. El error de espacio tiene clase y texto propios (`InsufficientSpaceError`), distintos de «Formato o cota no soportada» y de autenticidad. `[06]` verifica por streaming con una sola autenticidad; `[07]` sin clave marca los campos como **«sin verificar»**.

Dictamen: `docs/reviews/V12-SEC-DESIGN.md` — **APROBADA CON CONDICIONES**. Evidencia de FASE 3: `docs/evidence/V12-F3-TESTS.md`. **No se ha ejecutado `P-V12-REAL` sobre las fotos reales ni se ha publicado o comiteado este incremento.**

---

## 1. Requisitos previos y versión real del entorno

Entorno verificado: **macOS 15.8.2** (kernel Darwin 24.6.0, arquitectura x86_64). No se requieren servicios de red ni dependencias globales.

| Componente | Versión real verificada | Evidencia |
|---|---|---|
| Python | 3.14.9 | `docs/evidence/F2-VERIFICATION.md` §1-§2 y `docs/evidence/F3-TESTS.md` §2 |
| `cryptography` | 46.0.7 | `docs/evidence/F2-VERIFICATION.md` §3 y §5; `docs/evidence/V11-F2-VERIFICATION.md` §1-§5 |
| `rich` | 14.2.0 | `docs/evidence/F2-VERIFICATION.md` §3 |
| `pytest` | 8.4.2 | `docs/evidence/F2-VERIFICATION.md` §3 |
| `PyNaCl` | 1.6.2 | `docs/evidence/F2-VERIFICATION.md` §3 y §5 |
| `cffi` (transitiva) | 2.1.1 | `docs/evidence/F2-VERIFICATION.md` §3 y §4 |

Notas sobre el intérprete (`docs/evidence/F2-VERIFICATION.md` §1): `python3` en `PATH` corresponde a 3.15.2 y `/usr/bin/python3` a 3.9.6; **ninguno se usó**. Se empleó el toolchain gestionado por Hermes, Python 3.14.9, con wheels disponibles para todas las dependencias fijadas. La biblioteca seleccionada para AES-256-GCM es `cryptography` (API `AESGCM`), según el veredicto de `docs/evidence/F2-VERIFICATION.md` §5; `PyNaCl` queda como comparativa documentada porque su primitiva de alto nivel es XChaCha20-Poly1305 y su vía AES-GCM no es utilizable en este entorno.

No se instalan dependencias globales: todo ocurre dentro de `.venv/`, conforme a la gobernanza del BRIEF §11.

## 2. Creación del entorno virtual e instalación con versiones fijadas

Comandos reproducibles en el entorno verificado (idénticos a `docs/evidence/F2-VERIFICATION.md` §2-§3):

```bash
cd <HOME>/Desktop/BlackVault
BASE=$(find <HOME>/.hermes/tools -maxdepth 3 -type f -name 'python3.14' 2>/dev/null | grep -v '/venv/' | head -1)
"$BASE" -m venv .venv
.venv/bin/python -V
.venv/bin/python -m pip install --disable-pip-version-check \
  'cryptography==46.0.7' 'PyNaCl==1.6.2' 'pytest==8.4.2' 'rich==14.2.0'
```

Si `python3.14` está disponible en `PATH`, el comando equivalente es `python3.14 -m venv .venv`. La instalación registró `Successfully installed ...` con `pip 26.2.2` dentro del venv (`docs/evidence/F2-VERIFICATION.md` §2-§3). No se instaló `argon2-cffi` (Argon2id no se habilita en v1.1, decisión 3).

Verificación de las versiones instaladas:

```bash
.venv/bin/python -m pip show cryptography PyNaCl pytest rich | grep -E '^(Name|Version):'
```

`pyproject.toml` declara dependencias fijadas (`cryptography==46.0.7`, `rich==14.2.0`, `PyNaCl==1.6.2`) y `pytest==8.4.2` en el extra `dev` (H-03 corregido en el ciclo 1). La instalación reproducible puede hacerse con `pip install .` y, para desarrollo, `pip install '.[dev]'`; el comando `pip show` anterior sirve para confirmar las versiones realmente instaladas.

## 3. Comando de ejecución

```bash
cd <HOME>/Desktop/BlackVault
PYTHONPATH=src .venv/bin/python -m blackvault
```

`PYTHONPATH=src` es necesario: sin él se produce `No module named blackvault` (`docs/reviews/QA-REPORT.md` OBS-02). Para entornos sin soporte ANSI puede añadirse `NO_COLOR=1`. La opción `00` cierra la sesión imprimiendo `Sesión finalizada. BLACKVAULT.`; `0` no es una opción válida y muestra un error controlado (`docs/reviews/QA-REPORT.md` OBS-01).

## 4. Menú principal: opciones 00-11

| Opción | Nombre | Función |
|---|---|---|
| `[01]` | Encrypt File | Pide la ruta del archivo, selecciona o genera una clave, muestra la advertencia previa y solicita confirmación antes de cifrar. Escribe `<archivo>.enc` sin modificar el original. Si el destino existe, exige autorización explícita para sobrescribirlo. |
| `[02]` | Decrypt File | Pide la ruta `.enc`, selecciona la clave, verifica la etiqueta y descifra. Si la clave es incorrecta o el archivo fue manipulado, cancela sin generar salida parcial. La sobrescritura requiere confirmación. |
| `[03]` | Generate Encryption Key | Genera una clave aleatoria de 256 bits con el RNG del sistema operativo, la guarda en el almacén y muestra el `key_id` y la clave en Base64 **precedidos de la advertencia de exposición**. |
| `[04]` | Import Encryption Key | Importa un sobre JSON de respaldo o una clave en Base64, con validación estricta de formato. Véase el apartado 5. |
| `[05]` | Export / Backup Key | Selecciona una clave, pide la ruta de destino, advierte del riesgo y exporta el sobre JSON con el material en Base64. |
| `[06]` | Verify Encrypted File | Verifica integridad y autenticidad sin entregar contenido descifrado; informa de la versión del formato y del `key_id` asociado. Acepta `.enc` v1 y `.bvault` v2. |
| `[07]` | File Information | Muestra metadatos del archivo cifrado (versión, longitud del plaintext, modo, entre otros) sin descifrar contenido ni revelar la clave. |
| `[08]` | Key Information | Lista los metadatos de las claves del almacén o muestra los de un `key_id` concreto: identificador, fecha de creación, algoritmo y versión. Nunca muestra material secreto. |
| `[09]` | Security Configuration | Muestra el almacén de claves, el algoritmo, la versión del formato, el límite de 64 MiB de la operación única y el estado de Argon2id y del streaming. Argon2id figura como «no disponible en v1 hasta decisión del CO» (decisión 3); el streaming figura como **`ACTIVADO (v1.1 · cierre de Seguridad 2026-11-27)`**. |
| `[00]` | Exit | Finaliza la sesión de ordenada. |
| `[10]` | Encrypt Folder | **Disponible en v1.1.** Cifra una carpeta en un contenedor único `.bvault` con manifiesto cifrado en el flujo de chunks; verifica espacio libre, toma instantánea y aborta sin salida ante cambios concurrentes. |
| `[11]` | Decrypt Folder | **Disponible en v1.1.** Restaura un contenedor `.bvault`, verifica todos los chunks y el registro de cierre, y promueve el árbol solo si el destino no existe. |

Las opciones `[10]` y `[11]` son la interfaz decidida para el incremento v1.1 (decisión v1.1-4, `DECISIONS.md` §39) y **conservan sin cambios el contrato de las opciones `00`-`09`**. Están habilitadas en el producto tras el cierre de Seguridad y la activación de la barrera (`docs/reviews/V11-SEC-FINAL-CLOSURE.md`).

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

Límite: archivos de hasta **64 MiB** en modo de operación única; por encima se usa automáticamente el streaming autenticado de v1.1 (barrera activada, `STREAMING_APPROVED = True`). El umbral de 64 MiB solo enruta en cifrado; en descifrado y verificación manda la versión/flags autenticados.

## 7.1 Formato `.bvault` de v1.1 (implementado, aprobado y activado)

El incremento v1.1 implementa un **contenedor único `.bvault` con manifiesto cifrado** (opción B1, cerrada por el CO en `DECISIONS.md` punto 10). Los nombres, las rutas relativas y la estructura del directorio viajan cifrados y autenticados: no se filtran en claro. El formato se especificó en `docs/spec/BLACKVAULT-V1.1-SPEC.md` §7.2, §10.3 y §12, se evaluó en `docs/reviews/V11-SEC-DESIGN-DECISION.md` y quedó **cerrado y activado** en `docs/reviews/V11-SEC-FINAL-CLOSURE.md`.

- **Cabecera v2 de 78 bytes.** Los modos nuevos escriben `version = 0x0002`. `header_len` se deriva de la única serialización canónica (`8+2+1+1+1+16+1+12+4+8+4+8+8+4`), no es el literal 69, y `metadata_len = 0`. Las cotas se validan antes de cualquier bucle o asignación de memoria.
- **Cifrado por chunks.** AES-256-GCM sobre fragmentos de 1 MiB por defecto, con AAD que incluye la cabecera leída byte a byte, el índice del chunk y su longitud. Los registros del manifiesto viajan **dentro del flujo de chunks**, nunca en `metadata`.
- **Nonce y presupuesto.** Nonce de 12 bytes = prefijo aleatorio `R` de 32 bits más contador de 64 bits **global y monótono por clave, nunca reiniciado por operación**; `R` es solo defensa en profundidad. Presupuesto efectivo de **2^32 invocaciones AES-GCM por clave**, con rotación anticipada y reserva atómica crash-safe del rango de contadores (`V11-SEC-FINAL-CLOSURE.md` §2.1).
- **Registro de cierre.** `K_commit` se deriva con HKDF-Expand desde la clave maestra —nunca desde `key_id`— con dominio separado y se usa exclusivamente para `commit_tag`. Es una **prueba de completitud de la secuencia de chunks**; **no es key commitment** y no debe presentarse como tal.
- **Compatibilidad.** Los `.enc` v1 (`0x0001`) se leen con un **analizador separado**, sin degradación y **sin auto-conversión**; los archivos nuevos usan `0x0002`. Cualquier otra versión se rechaza con mensaje operativo (CA-V11-12 y prueba P-36 de la spec v1.1).
- **Cotas y decisiones operativas (v1.1-2 y v1.1-8).** Umbral de 64 MiB configurable, que solo enruta en cifrado; `chunk_size` 1 MiB; `MAX_CHUNK_SIZE` 64 MiB; `MAX_ENTRIES` 100000; longitud máxima de ruta 4096 bytes; `MAX_FILE_SIZE` configurable con valor de prueba ≥ 1.3 GB más margen; comprobación de espacio libre de ≈2× el volumen antes de crear temporales (`BLACKVAULT_SPACE_FACTOR`, por defecto 2.0, mínimo 1.0, siempre +64 MiB). No se conservan metadatos del sistema de archivos (permisos, propietario, fechas); se rechazan enlaces simbólicos y tipos no regulares; se toma una instantánea al enumerar y cualquier borrado, renombrado o modificación posterior aborta sin salida; la promoción del árbol restaurado es atómica **solo si el destino no existe**.
- **Errores y secretos.** Todas las causas de autenticidad —clave incorrecta, etiqueta inválida, truncado, reordenamiento, duplicación, inserción, commit inválido, manifiesto manipulado o cambio concurrente de fuentes— producen un **mensaje uniforme e indistinguible**, sin claves, nonces ni etiquetas. Los errores de formato o cota usan un mensaje operativo distinto. Ningún log, reporte ni configuración contiene secretos.

Este formato **está implementado y activo**: el producto cifra y descifra carpetas con `[10]`/`[11]` y escribe y lee contenedores `.bvault` v2. **El directorio real de fotos ya fue cifrado y verificado** (`docs/evidence/V11-REAL-FOLDER.md`).

## 8. Ejecución de pruebas y lectura de la evidencia

```bash
cd <HOME>/Desktop/BlackVault
PYTHONPATH=src .venv/bin/python -m pytest
```

El estado **auditado** fue de `113 passed, 2 skipped` (`docs/evidence/V11-F3-TESTS.md` §7.2; reproducido en `docs/reviews/V11-QA-REVERIFY.md` R-01 y `docs/reviews/V11-CODE-REVERIFY.md` §4). Tras la activación de la barrera, los dos SKIP de `tests/unit/test_streaming.py` pasaron a ser pruebas activas y el estado informado del producto es **115 pruebas, 0 SKIP**. Las cifras anteriores (v1.0: `53 passed, 2 skipped`) y la auditoría inicial (`34 passed, 2 skipped`) permanecen citadas en `docs/evidence/F3-TESTS.md` §7 y `docs/reviews/QA-REPORT.md` V-05.

Evidencia para su lectura:

- `docs/evidence/F3-TESTS.md` — comando literal, versiones reales, salida de pytest y cobertura caso por caso.
- `docs/evidence/V11-F3-TESTS.md` — ciclo de corrección 1 (H-1..H-7, QA-01/03/04), batería y medición de memoria.
- `docs/reviews/V11-QA-REVERIFY.md` — **APROBADO 13/13**, RSS plano y contenedor de 1,3 GiB con hashes idénticos.
- `docs/reviews/V11-CODE-REVERIFY.md` — Code Review **APROBADO**, sin hallazgos bloqueantes.
- `docs/reviews/V11-SEC-FINAL-CLOSURE.md` — **CONDICIONES CERRADAS CON OBSERVACIONES** y activación autorizada.
- `docs/evidence/V11-F2-VERIFICATION.md` — `cryptography` 46.0.7, HKDF-Expand, AES-256-GCM y batería de referencia 9/9.
- `docs/reviews/QA-REPORT.md` — batería independiente de 13 pruebas, 10 escenarios de CLI y verificaciones V-01 a V-07; veredicto **APROBADO CON CONDICIONES**.
- `docs/reviews/SEC-FORMAT-REVIEW.md` — revisión criptográfica inicial; streaming bloqueado en ese momento (historia de v1.0).

## 9. Limitaciones conocidas y decisiones vigentes

- **Streaming y carpetas: implementados, aprobados y activados.** `docs/reviews/V11-SEC-FINAL-CLOSURE.md` cerró 5/5 hallazgos y 8/8 condiciones con observaciones no bloqueantes (P-34: disco físicamente lleno no simulado; P-38: crash real de SO no producido; R-1: `[06]` materializa el contenedor en RAM; R-2/R-3: indirectez del test de H-7 y `authenticate_stream_bytes` sin barrera por ser solo lectura). `STREAMING_APPROVED = True`, `[10]`/`[11]` disponibles y `.bvault` operativo. El directorio real de fotos ya fue cifrado y verificado (`docs/evidence/V11-REAL-FOLDER.md`).
- **Publicación del incremento v1.1.** Requiere autorización expresa adicional del CO (`DECISIONS.md` puntos 9 y 32, decisión v1.1-7), no incluida en la autorización v1.0 ni en la activación del streaming.
- **Argon2id no disponible en v1.1.** Decisión 3 del CO; la API existe en `cryptography` 46.0.7 pero permanece deshabilitada y no se instaló `argon2-cffi` (`docs/evidence/F2-VERIFICATION.md` §4). La opción `[09]` lo informa.
- **Cotas del formato v2.** Ruta máxima 4096 bytes y `MAX_ENTRIES` 100000; `MAX_CHUNK_SIZE` 64 MiB; `STREAM_MAX_FILE_SIZE` 8 GiB por defecto desde v1.2, configurable con `BLACKVAULT_STREAM_MAX_FILE_SIZE`.
- **Primera entrega macOS con núcleo portable.** Linux y Windows quedan para una entrega posterior (decisión 2, `DECISIONS.md` §23). La batería se ejecutó solo en macOS; `docs/reviews/QA-REPORT.md` QA-13b marca Linux y Windows como BLOQUEADOS y no afirma cobertura multiplataforma.
- **ACL de Windows pendiente.** En Windows no se establece una ACL de solo propietario y `is_restricted` devuelve `False` (hallazgo H-10 de `docs/reviews/CODE-REVIEW.md`). No es bloqueante mientras la entrega sea macOS, pero debe documentarse y resolverse antes de soportar Windows.
- **Respaldo Base64 literal.** H-01 corregido en el ciclo 1: se admite `id:base64` y el Base64 puro exige el ID original; véase el apartado 5 y `docs/KEY-BACKUP-RECOVERY.md`.
- **Dependencias fijadas en el manifest.** `pyproject.toml` declara `cryptography==46.0.7`, `rich==14.2.0`, `PyNaCl==1.6.2` y `pytest==8.4.2` en el extra `dev` (H-03 corregido en ciclo 1).
- **Puertos Docker en `0.0.0.0`.** n8n (5678), brain-service (8001) y ollama (11434) se publican en todas las interfaces. Es un riesgo de **infraestructura del departamento**, no parte del producto; se reporta en `DECISIONS.md` §28 y `docs/spec/BLACKVAULT-SPEC.md` §16. No se ha autorizado recrear los contenedores.

El estado completo de hallazgos y su documentación está en `docs/SECURITY-LIMITATIONS.md`.

## Gobernanza

No se publicará ni se realizará commit o push sin autorización explícita del CO. No se escribirán ni modificarán archivos fuera del directorio autorizado del proyecto, no se instalarán dependencias globales, no se publicarán claves ni secretos, no se aprobará el propio trabajo y no se afirmará que una prueba pasó sin evidencia citada. La puerta F1-05 y las aprobaciones de QA, Seguridad y Code Reviewer siguen rigiendo según `DECISIONS.md`, `BLOCKERS.md` y `docs/reviews/CODE-REVIEW.md` §5; el cierre final y la activación se registran en `docs/reviews/V11-SEC-FINAL-CLOSURE.md`. La publicación en GitHub del incremento v1.1 exige autorización expresa adicional (decisión v1.1-7). Toda causa de autenticidad se informa con el mensaje uniforme y ningún log, reporte ni configuración incluye secretos.

## Documentación adicional

- `docs/spec/BLACKVAULT-V1.1-SPEC.md` — requisitos del incremento v1.1 (implementado, aprobado y activado).
- `docs/INSTALL.md` — instalación desde entorno limpio.
- `docs/USER-MANUAL.md` — manual de usuario con recetas paso a paso.
- `docs/ARCHITECTURE.md` — capas, dependencias y estructura de directorios.
- `docs/KEY-BACKUP-RECOVERY.md` — respaldo y recuperación de claves.
- `docs/SECURITY-LIMITATIONS.md` — limitaciones y estado de hallazgos.
- `CHANGELOG.md` — versión y estado.
