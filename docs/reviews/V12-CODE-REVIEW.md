# BLACKVAULT v1.2 — Revisión independiente de código

- **Documento:** `docs/reviews/V12-CODE-REVIEW.md`
- **Rol:** Independent Code Reviewer — Departamento de Ingeniería (Hermes).
- **Fecha:** 2026-11-27 (CST, UTC-06:00).
- **Régimen:** **SOLO LECTURA.** No se ha modificado ningún archivo de spec, acta, `DECISIONS.md`, código ni tests. **Único archivo escrito: el presente acta.**
- **Objeto:** Auditoría de código del incremento v1.2 ya implementado: verificar C-1..C-8 con cita `archivo:línea`, la integridad de SF-1..SF-5, el cumplimiento de la evidencia de Fase 3 y la ausencia de regresiones.
- **Documentos leídos:** `docs/spec/BLACKVAULT-V1.2-SPEC.md`, `docs/reviews/V12-SEC-DESIGN.md`, `docs/evidence/V12-F3-TESTS.md`, `DECISIONS.md` (puntos 14-17).
- **Código leído íntegramente:** los 55 archivos `.py` bajo `src/blackvault/` y los 15 módulos bajo `tests/` (3402 + 2052 líneas de código). Se ejecutó la suite completa; los módulos de prueba v1.1/v1.0 se verificaron por ejecución dentro de las 151 pruebas.

> Convenciones: **[VERIFICADO]** = cita directa de código o salida real de comando. **[HALLAZGO]** = defecto confirmado con cita. **[OBSERVACIÓN]** = hecho no bloqueante. **[NO VERIFICADO]** = no se pudo ejecutar en este entorno.

---

## 1. Veredicto

> ## **APROBADO CON CONDICIONES**

El núcleo criptográfico y los ocho puntos C-1..C-8 están **sustancialmente implementados**: la cota es 8 GiB y no se eliminó, la guarda de espacio es única y compartida, la autenticidad de `[06]`/`[07]` es una sola implementación streaming, los sufijos no colisionan, SF-1..SF-5 permanecen intactos, la CLI no importa `core/` ni `cryptography`, no hay secretos en logs y la suite real ejecutada da **151 passed, 0 fallos, 0 SKIP**. No se encontró fallo criptográfico, ni salida parcial, ni materialización del payload en RAM.

**No se aprueba sin reservas** por tres hallazgos: uno **ALTO** (regresión real que rompe la importación de `verifier` en Python ≤3.13, rango declarado soportado), uno **MEDIO** (condición documental C-7 incumplida) y uno **BAJO** (orden de validación del factor C-6 en `[10]`/`[11]`). La implementación queda aprobada **supeditada a la resolución de H-01, H-02 y H-03** antes de aceptación final o publicación.

---

## 2. Hallazgos

| ID | Severidad | Título | Cita |
|---|---|---|---|
| **H-01** | **ALTA** | Regresión: `Header` dejó de importarse; `verifier` falla al evaluar anotaciones | `src/blackvault/integrity/verifier.py:12,18` |
| **H-02** | **MEDIA** | C-7: política de symlinks en archivos individuales no documentada | `docs/reviews/V12-SEC-DESIGN.md:119,145`; `docs/USER-MANUAL.md:120` |
| **H-03** | **BAJA** | C-6: factor <1.0 se rechaza después de la lectura en `[10]`/`[11]` | `src/blackvault/services/folder_service.py:96-122,151-152` |

### H-01 — ALTA — Regresión de importación en `integrity/verifier.py`

**[VERIFICADO]** El archivo conserva la anotación `header: Header` (`verifier.py:18`) pero la línea de importación se cambió a `from .format import HEADER_LEN_V2, HeaderV2, parse_header_v2, parse_stream_body, split_file` (`verifier.py:12`), que **ya no incluye `Header`**. No hay `from __future__ import annotations` en el módulo.

**[VERIFICADO — ejecutado]** En el entorno disponible (Python 3.14.9, PEP 649: anotaciones diferidas):

```
typing.get_type_hints(VerificationResult) → NameError: name 'Header' is not defined
typing.get_type_hints(structural_check)   → NameError: name 'Header' is not defined
eval(...) sobre la anotación              → NameError: name 'Header' is not defined
```

**[VERIFICADO — regresión]** En la línea base `git show HEAD:src/blackvault/integrity/verifier.py:6` constaba `from .format import Header, split_file`. El nombre se perdió al añadir el analizador v2 en v1.2.

**Impacto:** en Python **3.10-3.13** (`pyproject.toml:5` declara `requires-python = ">=3.10"`), donde las anotaciones se evalúan al definir la clase, **`import blackvault.integrity.verifier` falla en tiempo de importación**. Ese módulo lo cargan `VerificationService` (`services/verification_service.py:7,9`), `InfoService` (`services/info_service.py:5`) y por tanto el menú CLI (`cli/menu.py:10-11`) y `bench.py:19`: el producto no arranca en la mayoría de las versiones soportadas. Las 151 pruebas no lo detectan porque se ejecutan solo en 3.14. **[NO VERIFICADO]** ejecución real en 3.13 (no hay intérpreter disponible); se infiere de la semántica PEP 563/649 y está probado por el `NameError` anterior.

**Remediación:** añadir `Header` a la importación de `verifier.py:12`. Un cambio de una línea; sin implicaciones criptográficas.

### H-02 — MEDIA — C-7: symlinks en archivos individuales sin documentar

**[VERIFICADO]** `validate_input_file` usa `candidate.resolve(strict=True)` y `resolved.is_file()` (`src/blackvault/files/paths.py:21-24`): **sigue enlaces simbólicos** y acepta un symlink que apunta a un archivo regular. No hay `lstat` en la vía individual. En carpetas, en cambio, `walk.py:53-61,80-83` rechaza symlinks y tipos no regulares con `lstat`.

**[VERIFICADO]** La condición C-7 exige explícitamente documentar este comportamiento en el manual: `docs/reviews/V12-SEC-DESIGN.md:119` y `:145`. La documentación actual (`docs/USER-MANUAL.md:120`, `README.md:164`, `docs/SECURITY-LIMITATIONS.md:59`) solo describe el rechazo estricto **de carpetas**; una búsqueda exhaustiva sobre `README.md`, `CHANGELOG.md`, `PROJECT_STATUS.md`, `TASK_BOARD.md`, `DECISIONS.md` y `docs/` no encontró ninguna mención de `symlink`/`enlace` referida a `[01]`/`[02]`.

**Impacto:** el usuario no puede saber que un archivo individual enlazado se procesa siguiendo el enlace. No es un filtro por tipo (prohibido) ni un fallo criptográfico; es una **condición documental del dictamen** incumplida.

**Remediación:** añadir al manual una frase explícita sobre `validate_input_file` con symlinks en `[01]`/`[02]`; si se decide rechazarlos, hacerlo con `lstat` como cambio de código registrado y revisado.

### H-03 — BAJA — C-6: validación del factor después de la lectura en `[10]`/`[11]`

**[VERIFICADO]** La condición C-6 exige rechazo operativo de `<1.0` **antes de cualquier lectura o temporal** (`docs/reviews/V12-SEC-DESIGN.md:95,144`). `[01]` y `[02]` lo cumplen: `validate_space_factor()` es la primera instrucción de `encrypt_file` (`services/encryption_service.py:41`) y de `decrypt_file` (`services/decryption_service.py:31`), antes de `validate_input_file`.

**[VERIFICADO]** En carpetas no ocurre así: `encrypt_folder` enumera y **hashea todo el árbol** (`services/folder_service.py:96,103-114`) antes de `ensure_free_space` (`:122`), y `decrypt_folder` lee la cabecera del contenedor (`:151`) antes de `ensure_free_space` (`:152`). `validate_space_factor` solo se ejecuta dentro de `ensure_free_space` (`files/space.py:60`); `folder_service` no lo invoca explícitamente.

**Impacto:** con factor inválido, la operación lee las fuentes y solo después rechaza. No hay temporales ni salida parcial (la guarda precede a `AtomicWriter`/`mkstemp`), ni fuga de secretos; es una desviación de orden, no de resultado.

**Remediación:** invocar `validate_space_factor()` al inicio de `encrypt_folder` y `decrypt_folder`, antes de `walk_folder`/`_iter_container_size`.

### O-01 — Observación (informativa, no bloqueante)

`config/settings.py:6` mantiene `VERSION = "1.1.0"`, `__init__.py:2` `__version__ = "1.1.0"` y el banner muestra «Versión 1.1.0» (`cli/banner.py:21`), y `CHANGELOG.md` no registra entrada `[1.2.0]`. No es una regresión funcional, pero el número de versión no refleja el incremento entregado; conviene actualizarlo antes de cierre.

---

## 3. Verificación de los nueve puntos solicitados

### 3.1 C-1 — Cota 8 GiB sin eliminar

**[VERIFICADO]** `config/settings.py:37-43`: `STREAM_MAX_FILE_SIZE = int(os.environ.get("BLACKVAULT_STREAM_MAX_FILE_SIZE", str(8 * 1024 ** 3)))`. La cota **se conserva** y sigue aplicándose en escritura (`core/streaming.py:75,98,126`) y lectura (`integrity/format.py:200`), siempre como `UnsupportedFormatError`. Decisión D-9 registrada en `DECISIONS.md` punto 16. Test: `tests/unit/test_v12_space.py:22-23`. **CUMPLE.**

### 3.2 C-2/C-3 — `InsufficientSpaceError`, guarda única y fail-closed

**[VERIFICADO]** `errors/exceptions.py:98` declara `class InsufficientSpaceError(BlackVaultError):` — **subclase directa**, hermana de `UnsupportedFormatError` (`:92`). Texto exacto de insuficiencia en `files/space.py:76-82` y variante `OSError` sin cifras en `:69-73`, ambos coincidentes con `V12-SEC-DESIGN.md:74-78`. No incluyen clave, `key_id`, nonce, tag ni detalle de primitiva.

**[VERIFICADO]** `files/space.py` es la **única** implementación: `grep -rn "disk_usage" src/` devuelve solo `space.py:67`. La invocan los tres servicios: `encryption_service.py:51` (`[01]`), `decryption_service.py:43,67` (`[02]`), `folder_service.py:122,152` (`[10]`/`[11]`), siempre **antes** de `AtomicWriter.__enter__` (`safe_write.py:25-31`) y del `mkstemp` de `decrypt_folder` (`folder_service.py:155`). Fail-closed en `OSError` (`space.py:66-73`). Test de identidad de objeto y de ausencia de otras llamadas: `tests/unit/test_v12_space.py:117-128`. **CUMPLE.**

### 3.3 C-4 — Extensiones y sufijos

**[VERIFICADO]** `files/paths.py:29-32`: `[01]` añade `.bvault`; `.enc` queda para v1 (`decryption_service.py:58-68`, analizador separado). `output_path_for_decrypt` (`:35-52`) produce `.dec` para v1 y `_file.dec` para v2 individual; `output_path_for_folder_decrypt` (`:91-94`) produce `_restored`. Sin colisión: `tests/unit/test_v12_space.py:107-114` lo comprueba con `x.bvault` y `x.enc`. Decisión D-10 registrada en `DECISIONS.md` punto 16. **CUMPLE.**

### 3.4 C-5 — Una sola autenticidad, streaming, sin `require_approval`

**[VERIFICADO]** `core/streaming.py:304-317` (`authenticate_stream_file`) es un envoltorio delgado sobre `_authenticate_stream` (`:222-245`) con `reader` de archivo y `sink=None`, sin `BytesIO` ni RAM completa. `integrity/verifier.py:49-59` (`verify_v2_stream`) delega en él; no reimplementa la autenticidad. `VerificationService.verify_file` usa esa vía (`services/verification_service.py:17-27`), sin `read_bounded(4 GiB)`. `require_approval()` existe y se invoca en las cuatro operaciones de cifrado/descifrado (`:161,183,256,274`), **pero no** en `authenticate_stream_bytes` (`:288-301`) ni en `authenticate_stream_file`. `[07]` sin clave marca `autenticidad: "sin verificar"`, `verified: False`, `confiable: False` (`services/info_service.py:23-26,46-53`), decisión D-3 (`DECISIONS.md:16`); con clave autentica por la misma vía. Test de espía que confirma **una sola llamada** a `_authenticate_stream` con `sink=None`: `tests/integration/test_v12_individual.py:153-167`. **CUMPLE.**

### 3.5 C-6 — Factor de espacio

**[VERIFICADO]** `settings.py:48-50` fija `SPACE_FACTOR_DEFAULT = 2.0`, `SPACE_FACTOR_MIN = 1.0`, margen 64 MiB. `files/space.py:22-49` rechaza explícitamente `NaN`, infinitos, no numéricos y valores `<1.0` con `InvalidSpaceFactorError`. Rechazo antes de lectura en `[01]`/`[02]` (`encryption_service.py:41`, `decryption_service.py:31`); riesgo documentado en `README.md:23` y `docs/USER-MANUAL.md:47`. Tests: `test_v12_space.py:67-93`. **CUMPLE para `[01]`/`[02]`; CUMPLE PARCIAL para `[10]`/`[11]` — ver H-03.**

### 3.6 C-7 — Sin sniffing; symlinks

**[VERIFICADO]** No existe lista de extensiones, detección de magic bytes ni filtro por contenido: `validate_input_file` (`paths.py:15-26`) solo exige resolución y `is_file()`. Las fixtures ISO/ZIP/HEIC/MP4 son archivos renombrados y se aceptan (`tests/integration/test_v12_individual.py:58-72`). `walk.py:53-61,80-83` conserva el rechazo estricto de symlinks y tipos no regulares en `[10]`/`[11]`. **Sin sniffing: CUMPLE. Documentación de symlinks en individuales: NO CUMPLE — ver H-02.**

### 3.7 SF-1..SF-5 intactos

**[VERIFICADO]**
- **SF-1:** nonce = `R` aleatorio 32 bits + contador global monotónico 64 bits (`settings.py:29-30`; `core/nonce.py:64-82`, `build_nonce`/`split_nonce`).
- **SF-2:** presupuesto `2**32` y reserva atómica crash-safe con `fsync` + `os.replace` + `flock` (`settings.py:31`; `nonce.py:85-180`); invocación del commit contabilizada (`streaming.py:107`).
- **SF-3:** `K_commit = HKDF-Expand(master, "BLACKVAULT/COMMIT/v1" || key_id || H_stream, 32)` (`core/kdf.py:14,25-44`), dominio propio `COMMIT_DOMAIN` (`format.py:121`).
- **SF-4:** cabecera de **78 bytes derivada**, no literal: `HEADER_V2_STRUCT = struct.Struct(">8sHBBB16sB12sIQIQQI")` y `HEADER_LEN_V2 = HEADER_V2_STRUCT.size` (`format.py:117-118`); `raw` se conserva para AAD (`:143`).
- **SF-5:** manifiesto en el flujo de chunks, `metadata_len = 0` en archivo individual (`format.py:173`, `streaming.py:173-192`; `integrity/manifest.py:1-4`).
- AAD desde bytes leídos (`streaming.py:129-132,202-205`), dominio `BVCHNK01` (`format.py:120`), commit `BVCMIT01` (`:121`, `streaming.py:140-146,209-219`). Sin cambios. **CUMPLE.**

### 3.8 CLI sin `core/` ni `cryptography`; logs sin secretos; 151 pruebas reales

**[VERIFICADO]** `grep -rn "cryptography\|from \.\. import core\|core\." src/blackvault/cli/` → **sin coincidencias**. La CLI importa solo servicios, errores, logging, claves y `rich` (`cli/menu.py:2-16`, `cli/renderer.py:5-7`). `cryptography` aparece únicamente en `core/aead.py:2-3` y `core/kdf.py:8-9`.

**[VERIFICADO]** `logging/secure_logger.py:19-28` define allowlist de campos y patrón de redacción; `:60-64` redacta por nombre de campo y por valor (Base64 de 32 bytes / hex de 64). `key_id` (16 bytes → 32 hex) no dispara el patrón y es público. Test de siembra de clave, nonce y `commit_tag` con búsqueda en hex y Base64: `test_v12_individual.py:200-223` → 0 coincidencias.

**[VERIFICADO]** Suite ejecutada en este revisor (sección 5): **151 passed, 0 SKIP, 0 fallos**. Las pruebas de RSS usan subprocess real con `python -m blackvault.bench` y hook inyectado en servicios (`tests/unit/test_v12_memory.py:29-105`). **CUMPLE.**

### 3.9 Sin regresiones v1.0/v1.1 y sin salida parcial

**[VERIFICADO]** Las 115 pruebas preexistentes pasan dentro de las 151. `.enc` v1 se lee por analizador separado, bytes intactos y sin conversión (`decryption_service.py:58-72`; `test_v12_individual.py:144-150`). `STREAMING_APPROVED = True` sigue sin conmutarse en producto (`settings.py:22`); las pruebas solo lo conmutan en memoria (`tests/conftest.py:146-151`).

**[VERIFICADO]** Promoción atómica: `AtomicWriter` crea el temporal en el mismo directorio con modo 0600 antes de escribir, hace `fsync` + `os.replace`, y `__exit__` limpia si no hay `commit` (`safe_write.py:25-91`). El descifrado streaming promueve solo tras agotar todos los tags y verificar el commit (`streaming.py:268-285`; `_authenticate_stream` `:239-245`). Los casos adversariales comprueban ausencia de salida y de temporales huérfanos (`test_v12_individual.py:113-141,226-232`). **CUMPLE, salvo la regresión H-01.**

---

## 4. Conclusión sobre C-1..C-8

| ID | Condición | Estado |
|---|---|---|
| **C-1** | Cota 8 GiB, sin eliminar, con `BLACKVAULT_STREAM_MAX_FILE_SIZE` | **CUMPLE** — `settings.py:41-43`; `DECISIONS.md:16` |
| **C-2** | `InsufficientSpaceError` subclase directa, texto exacto y variante `OSError` | **CUMPLE** — `exceptions.py:98`; `space.py:69-82` |
| **C-3** | Guarda única compartida `[01]/[02]/[10]/[11]` antes de temporales, fail-closed | **CUMPLE** — `space.py:52-83`; 5 llamadores verificados |
| **C-4** | `.bvault` v2 / `.enc` v1; `_file.dec` y `_restored` sin colisión | **CUMPLE** — `paths.py:29-52,86-94` |
| **C-5** | Una sola autenticidad streaming; sin RAM, sin `require_approval`; `[07]` sin verificar | **CUMPLE** — `streaming.py:304-317`; `verifier.py:49-59`; `info_service.py:46-53` |
| **C-6** | Factor default 2.0 / mín 1.0 / rechazo <1.0 antes de lectura | **CUMPLE PARCIAL** — `[01]/[02]` sí; `[10]/[11]` no (H-03) |
| **C-7** | Sin sniffing ni filtro; política de symlinks documentada | **CUMPLE PARCIAL** — sin sniffing sí; documentación no (H-02) |
| **C-8** | Autorización operativa y D-3/D-9/D-10 registradas; `P-V12-REAL` no ejecutada | **CUMPLE** — `DECISIONS.md:16-17`; evidencia `:6,27,79` |

`P-V12-REAL` permanece **PENDIENTE** y no se afirma su ejecución (`docs/evidence/V12-F3-TESTS.md:79`); este revisor tampoco la ejecutó. La publicación sigue sin autorizarse (D-7).

---

## 5. Evidencia de ejecución

Comando ejecutado por este revisor en el repositorio, sin modificar archivos de código ni tests:

```text
$ cd <HOME>/Desktop/BlackVault
$ .venv/bin/python -m pytest -q
........................................................................ [ 47%]
........................................................................ [ 95%]
.......                                                                  [100%]
151 passed in 46.95s
EXIT=0
```

Comandos de solo lectura adicionales: `grep -rn "disk_usage" src/`, `grep -rn "cryptography\|core\." src/blackvault/cli/`, `git show HEAD:src/blackvault/integrity/verifier.py`, `typing.get_type_hints(...)` sobre todas las clases y funciones del paquete (2 fallos, ambos H-01).

---

## 6. Declaración final

Se declara que esta revisión ha sido **de solo lectura**: no se ha programado, instalado, cifrado, descifrado ni modificado spec, actas, `DECISIONS.md`, barreras, código ni tests. La única escritura es este acta. Los hallazgos se reportan con cita `archivo:línea` y, cuando fue posible, con salida real de ejecución; lo no ejecutado se marca expresamente como **[NO VERIFICADO]**.

**Veredicto: APROBADO CON CONDICIONES.** Condiciones obligatorias antes de aceptación final: **resolver H-01 (ALTA), H-02 (MEDIA) y H-03 (BAJA)**. H-01 es la única que afecta a la ejecución del producto en las versiones de Python declaradas soportadas. Si se modifica cualquier fijación SF-1..SF-5, se elimina la cota en lugar de fijarla en 8 GiB o se introduce una segunda implementación de autenticidad, este dictamen queda sin efecto y se reabre la revisión.
