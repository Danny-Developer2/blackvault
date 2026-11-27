# BLACKVAULT v1.2 — Re-verificación independiente de código (ciclo de corrección 1)

- **Documento:** `docs/reviews/V12-CODE-REVERIFY.md`
- **Rol:** Independent Code Reviewer — Departamento de Ingeniería (Hermes).
- **Fecha:** 2026-11-27 (CST, UTC-06:00). Repositorio: `<HOME>/Desktop/BlackVault`, rama `main`, sin commit ni publicación.
- **Régimen:** **SOLO LECTURA.** No se ha modificado código, spec, decisiones, actas previas ni documentación de usuario. **Único archivo escrito en el repositorio: el presente acta.**
- **Objeto:** Re-verificación rápida tras el ciclo 1 de corrección de `docs/reviews/V12-CODE-REVIEW.md` (H-01, H-02, H-03, O-01) y `docs/reviews/V12-QA-REPORT.md` (QA-V12-01..03), con lectura de `docs/evidence/V12-F3-TESTS.md` §«Ciclo de correccion 1» y del código/documentación actuales.
- **Convenciones:** **[VERIFICADO]** = cita directa de código o salida real de comando. **[PENDIENTE]** = actividad externa no ejecutada, sin contenido falsificado.

---

## 1. Veredicto

> ## **APROBADO**

Los siete puntos solicitados están **verificados**. Las cuatro condiciones que motivaron el dictamen anterior (`APROBADO CON CONDICIONES`) se han resuelto: **H-01** (ALTA), **H-02** (MEDIA), **H-03** (BAJA) y **O-01**; y se han cerrado además las dos condiciones documentales de QA (**QA-V12-01**, **QA-V12-02**). La suite real ejecutada por este revisor da **151 passed, 0 failed, 0 skipped, EXIT=0**.

No subsiste ningún hallazgo de código. `P-V12-REAL` (QA-V12-03) permanece **PENDIENTE** por ausencia de la ruta de datos en este entorno: es una actividad de aceptación sobre datos reales, no una condición de código, y **no se afirma su ejecución**. Tampoco se ha autorizado commit ni publicación (D-7).

---

## 2. Tabla de verificación (7 puntos)

| # | Punto | Resultado | Evidencia (`archivo:línea` / comando real) |
|---|---|---|---|
| 1 | **H-01** — `verifier.py` importa `Header`; `get_type_hints(VerificationResult)` resuelve en Python 3.14 | **VERIFICADO** | `src/blackvault/integrity/verifier.py:12` importa `HEADER_LEN_V2, Header, HeaderV2, ...`; la anotación `header: Header` sigue en `:18`. Ejecución real con `.venv/bin/python` (3.14.9): `get_type_hints(VerificationResult)` → `{'valid': bool, 'header': <class 'blackvault.integrity.format.Header'>, 'message': str}`; las 7 funciones/clases del módulo resuelven sin `NameError` (antes 2 fallos). Véase §3.1. |
| 2 | **H-03** — `validate_space_factor()` antes de `walk_folder` y de la lectura de cabecera en `[10]`/`[11]` | **VERIFICADO** | Import en `src/blackvault/services/folder_service.py:34`; invocación en `encrypt_folder` `:92` (antes de `walk_folder(root)` en `:97` y del hash en `:104-115`) y en `decrypt_folder` `:146` (antes de `validate_input_file` `:147` y de `_iter_container_size` `:153`). Nota precisa: la instrucción inmediatamente anterior es el gate preexistente `_require_approval()` (`:91`, `:145`, H-4); `validate_space_factor()` es la primera instrucción de validación de espacio y precede a **toda** lectura/detemporal. Véase §3.2. |
| 3 | **O-01** — versión 1.2.0 en settings, `__init__` y banner; entrada `CHANGELOG` 1.2.0 | **VERIFICADO** | `src/blackvault/config/settings.py:6` → `VERSION = "1.2.0"`; `src/blackvault/__init__.py:2` → `__version__ = "1.2.0"`; `src/blackvault/cli/banner.py:21` → `f"Versión {settings.VERSION}..."` (deriva de `settings.VERSION`); `CHANGELOG.md:5` → `## [1.2.0] — 2026-11-27`, con H-01/H-03/O-01 en `:16-18`. `pyproject.toml:3` mantiene `version = "1.0.0"` (metadato de empaquetado, no citado en O-01; señalado como observación no bloqueante en §4). |
| 4 | **H-02 / QA-V12-02** — symlinks documentados en `[01]`/`[02]` | **VERIFICADO** | `docs/USER-MANUAL.md:120`: «en **archivos individuales** (`[01]`/`[02]`) la ruta se resuelve con `resolve(strict=True)` y `is_file()`: un enlace simbólico que apunta a un archivo regular **se acepta y se cifra por su destino**. Esto no es un filtro por tipo de contenido.» `docs/SECURITY-LIMITATIONS.md:59`: misma política, contraste con el rechazo estricto en carpetas. Coherente con `src/blackvault/files/paths.py:21-24`. |
| 5 | **QA-V12-01** — README y SECURITY-LIMITATIONS ya no dicen 2 GiB como defecto; cota 8 GiB | **VERIFICADO** | `README.md:21` y `README.md:194` → `STREAM_MAX_FILE_SIZE` **8 GiB** por defecto desde v1.2, configurable; `docs/SECURITY-LIMITATIONS.md:14` → **8 GiB** (con la acotación histórica «antes 2 GiB», no como defecto vigente) y `:58` → `STREAM_MAX_FILE_SIZE` 8 GiB desde v1.2. Búsqueda exhaustiva `grep -rn -i -E '2 GiB\|2GB\|2 GB' README.md docs/SECURITY-LIMITATIONS.md docs/USER-MANUAL.md` → única coincidencia el «antes 2 GiB» histórico de `:14`. Código: `src/blackvault/config/settings.py:35-43` (`8 * 1024 ** 3`, conserva `BLACKVAULT_STREAM_MAX_FILE_SIZE`). |
| 6 | **pytest -q real: 151 passed, 0 skipped** | **VERIFICADO** | Comando ejecutado por este revisor: `cd <HOME>/Desktop/BlackVault && .venv/bin/python -m pytest -q`. Salida real: `........ [47%] / ........ [95%] / ....... [100%] / 151 passed in 51.92s / EXIT=0`. Sin `skipped`, sin `failed`. Véase §3.3. |
| 7 | **SF-1..SF-5, barrera, cota 8 GiB y sin publicación intactos** | **VERIFICADO** | SF-1 `settings.py:29-30` (`NONCE_PREFIX_LEN=4`, `NONCE_COUNTER_LEN=8`), `core/nonce.py:64-82`; SF-2 `settings.py:31` (`2 ** 32`), `nonce.py:82-180` (reserva atómica `fsync`/lock); SF-3 `core/kdf.py:14,25-44`, `integrity/format.py:121`; SF-4 `format.py:117-118` (`HEADER_V2_STRUCT = struct.Struct(">8sHBBB16sB12sIQIQQI")`, `HEADER_LEN_V2` derivado = 78); SF-5 `format.py:173` (`metadata_len=0`, manifiesto en el flujo), `format.py:120-121` y `core/streaming.py:130,142,203,212` (AAD `BVCHNK01`/`BVCMIT01`). Barrera `settings.py:22` (`STREAMING_APPROVED = True`) y `streaming.py:42-43`. Sin publicación: `git log --oneline -1` → `e750792 BLACKVAULT 1.0.0 ...`; `git tag -l` vacío; `git branch -vv` → `main e750792 [origin/main]` sin adelanto; v1.2 permanece como cambios sin commitear. Véase §3.4. |

---

## 3. Detalle de ejecución

### 3.1 H-01 — resolución de anotaciones (comando real)

```text
$ cd <HOME>/Desktop/BlackVault
$ PYTHONPATH=src .venv/bin/python -c "... typing.get_type_hints(...) ..."
python module imported OK
VerificationResult   -> {'valid': <class 'bool'>, 'header': <class 'blackvault.integrity.format.Header'>, 'message': <class 'str'>}
VerificationResultV2 -> {'valid': <class 'bool'>, 'header': <class 'blackvault.integrity.format.HeaderV2'>, 'message': <class 'str'>}
verify               -> {'data': bytes, 'key': bytes, 'key_id': bytes, 'return': VerificationResult}
verify_v2            -> {'data': bytes, 'key': bytes, 'key_id': bytes, 'return': VerificationResultV2}
verify_v2_stream     -> {'key': bytes, 'key_id': bytes, 'return': VerificationResultV2}
structural_check     -> {'data': bytes, 'return': <class 'blackvault.integrity.format.Header'>}
structural_check_v2  -> {'data': bytes, 'return': <class 'blackvault.integrity.format.HeaderV2'>}
EXIT=0
```

**0 errores** frente a los 2 `NameError` del acta anterior. `PYTHONPATH=src` es necesario porque el paquete no está instalado en modo editable en el venv; `pyproject.toml:15` (`pythonpath = ["src"]`) hace que `pytest` lo resuelva automáticamente. Intérprete: Python 3.14.9 (PEP 649, anotaciones diferidas).

### 3.2 H-03 — orden de validación en `[10]`/`[11]`

```text
folder_service.py:91  _require_approval()                 # gate H-4 preexistente
folder_service.py:92  validate_space_factor()             # C-6: antes de cualquier lectura
folder_service.py:97  entries = walk_folder(root)
folder_service.py:104-115  1ª pasada: hash del árbol
folder_service.py:123  ensure_free_space(dest, estimated)

folder_service.py:145  _require_approval()                # gate H-4 preexistente
folder_service.py:146  validate_space_factor()             # C-6: antes de leer cabecera
folder_service.py:147  container = validate_input_file(source)
folder_service.py:153  expected_payload = _iter_container_size(container)
folder_service.py:154  ensure_free_space(dest, expected_payload)
```

`validate_space_factor` está importado en `:34` y definido en `src/blackvault/files/space.py:22-49` (rechaza NaN, infinitos, no numéricos y `< 1.0`). Con un factor inválido, la operación aborta **antes** de enumerar, hashear o leer la cabecera; no hay temporales ni salida parcial.

### 3.3 Evidencia de ejecución de la suite

```text
$ cd <HOME>/Desktop/BlackVault
$ .venv/bin/python -m pytest -q
........................................................................ [ 47%]
........................................................................ [ 95%]
.......                                                                  [100%]
151 passed in 51.92s
EXIT=0
```

Coincide con `docs/evidence/V12-F3-TESTS.md` §«Ciclo de correccion 1» (151 passed, 0 failed, 0 skipped, EXIT=0). No se activó ni desactivó `STREAMING_APPROVED`.

### 3.4 Intactividad de fijaciones y gobernanza

- **SF-1..SF-5:** sin cambios respecto al dictamen v1.2; las fijaciones se leen en las líneas citadas en la tabla y siguen cubiertas por las pruebas adversarias incluidas en las 151 pruebas.
- **Barrera:** `STREAMING_APPROVED = True` en producto (`settings.py:22`), `require_approval()` en `core/streaming.py:42-43`; las pruebas solo la conmutan en memoria.
- **Cota:** `STREAM_MAX_FILE_SIZE = 8 * 1024 ** 3` (`settings.py:41-43`), **no eliminada**; por encima, `UnsupportedFormatError` de cota, mensaje distinto del de espacio.
- **Sin publicación:** HEAD sigue en el commit v1.0.0, sin tags y sin adelanto respecto a `origin/main`; el trabajo v1.2 está sin commitear y D-7 (autorización expresa) no se ha activado.

---

## 4. Observaciones (no bloqueantes)

1. `pyproject.toml:3` declara `version = "1.0.0"` mientras la versión de aplicación es `1.2.0` (`settings.py:6`). O-01 no menciona este archivo; se registra para que el orquestador decida si lo sincroniza antes de empaquetar.
2. **QA-V12-03 / `P-V12-REAL`: PENDIENTE.** La ruta `Photos-1-005` no existe en este entorno. No se cifró ni restauró ninguna carpeta real; no se afirma resultado alguno. Debe ejecutarse solo con datos presentes, `df -h` previo y evidencia completa, y registrarse en `DECISIONS.md` y acta nueva.
3. La política de symlinks documentada en `[01]`/`[02]` describe el comportamiento **actual** (se sigue el enlace); no se introdujo filtro por tipo de contenido ni cambio de código.

---

## 5. Declaración final

Se declara que esta re-verificación ha sido **de solo lectura**: no se ha programado, instalado, cifrado, descifrado ni modificado spec, actas previas, decisiones, documentación de usuario, barreras, código ni tests. La única escritura es este acta. Toda afirmación de ejecución va acompañada de salida real; lo no ejecutado (`P-V12-REAL`) se marca expresamente como PENDIENTE.

**Veredicto: APROBADO.** Los 7 puntos solicitados están verificados y las condiciones H-01, H-02, H-03, O-01, QA-V12-01 y QA-V12-02 quedan cerradas. Quedan fuera de este dictamen la ejecución de `P-V12-REAL` (actividad de aceptación pendiente) y el commit/publicación (D-7, requiere autorización expresa). Si se modifica cualquier fijación SF-1..SF-5, se elimina la cota en lugar de fijarla en 8 GiB, se introduce una segunda implementación de autenticidad o se activa la publicación sin autorización, este dictamen queda sin efecto y se reabre la revisión.
