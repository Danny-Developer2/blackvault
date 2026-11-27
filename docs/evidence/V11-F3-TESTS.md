# BLACKVAULT v1.1 — Fase 3, acta de ejecución real de pruebas (F3)

- **Documento:** `docs/evidence/V11-F3-TESTS.md`
- **Fecha:** 2026-11-27 (CST, UTC-06:00).
- **Autor:** Senior Backend Engineer — Departamento de Ingeniería (Hermes).
- **Alcance:** FASE 3 del incremento v1.1. Implementación de streaming autenticado y contenedor de carpetas `.bvault`, con la barrera `STREAMING_APPROVED` intacta.
- **Régimen:** NO se hizo commit, push ni publicación. NO se cifró el directorio real `<HOME>/Downloads/Photos/Photos-1-001`: todos los datos son sintéticos y temporales (`tmp_path`). NO se modificaron el spec, las actas de revisión ni las decisiones.

## 1. Entorno verificado (salida real)

```console
$ cd <HOME>/Desktop/BlackVault
$ .venv/bin/python --version
Python 3.14.9
$ .venv/bin/python -c "import platform,sys; print(platform.platform()); print(sys.executable)"
macOS-15.8.2-x86_64-i386-64bit-Mach-O
<HOME>/Desktop/BlackVault/.venv/bin/python
$ .venv/bin/python -c "import importlib.metadata as m; print({p:m.version(p) for p in ['cryptography','pytest','rich','PyNaCl']})"
{'cryptography': '46.0.7', 'pytest': '8.4.2', 'rich': '14.2.0', 'PyNaCl': '1.6.2'}
```

## 2. Estado de la barrera (verificación real)

```console
$ grep -n 'STREAMING_APPROVED' src/blackvault/config/settings.py
22:STREAMING_APPROVED = False
```

`core/streaming.py` conserva `require_approval()` y lo ejecuta **antes** de cualquier lógica en `encrypt_stream`/`decrypt_stream`. La CLI y los servicios no escriben esa variable: las pruebas la conmutan **solo en memoria** mediante el fixture `v11_enabled` (`monkeypatch`). La prueba `test_barrier_remains_off_by_default` verifica que el valor por defecto sigue siendo `False` y que la llamada se rechaza con `StreamingNotApprovedError`. Las dos pruebas originales de `tests/unit/test_streaming.py` permanecen en SKIP con el motivo documentado.

## 3. Comando y resultados

```console
$ .venv/bin/python -m pytest -q
...............................................................ss....... [ 65%]
......................................                                   [100%]
=========================== short test summary info ============================
SKIPPED [1] tests/unit/test_streaming.py:11: pendiente de aprobación de Seguridad
SKIPPED [1] tests/unit/test_streaming.py:16: pendiente de aprobación de Seguridad
108 passed, 2 skipped in 5.13s
```

### 3.1 Sección de resultados

| Concepto | Valor observado |
|---|---|
| Comando ejecutado | `.venv/bin/python -m pytest -q` |
| Código de salida | `0` |
| Pruebas superadas | **108** |
| Pruebas fallidas | **0** |
| Pruebas omitidas | **2** (`test_streaming.py:11`, `test_streaming.py:16`; motivo: pendiente de aprobación de Seguridad) |
| Pruebas originales v1.0 | Las 13 originales y el resto de la batería previa (53 pruebas) siguen pasando |
| Pruebas v1.1 añadidas | 55 (núcleo, streaming adversarial y carpetas) |
| Duración | 5.13 s |
| SO / Python | macOS 15.8.2 / Python 3.14.9 |
| Dependencias | cryptography 46.0.7, pytest 8.4.2, rich 14.2.0, PyNaCl 1.6.2 |
| Datos | Sintéticos, generados en `tmp_path`; ningún archivo del directorio real de fotos fue leído ni cifrado |

### 3.2 Ciclos de corrección

| Ciclo | Resultado | Causa y corrección |
|---|---|---|
| 1 | 107 passed, 2 skipped; 1 fallo | Longitud de ruta declarada (12) distinta de `b"../secreto"` (10) en la prueba de traversal autenticado. Corregido a 10. |
| 2 | 108 passed, 2 skipped | Limpieza de imports eliminó `serialize_manifest`, usado por `FolderService`; `NameError` en 7 pruebas de carpeta. Restaurado el import. |
| 3 | **108 passed, 2 skipped** | Batería final verde, sin fallos. |

El límite autorizado era de 3 ciclos; se alcanzó el resultado en el ciclo 3.

## 4. Cobertura v1.1 ejecutada

| Área | Casos ejecutados (resultado PASS) |
|---|---|
| Cabecera v2 | `header_len = 78` derivado de la única serialización canónica; kind `0x01`/`0x02`; `flags` y `metadata_len` estrictos; rechazo temprano de versión, suite, nonce_len, chunk_size=0, chunk_count, plaintext_len y entry_count fuera de cota; `chunk_count == ceil(plaintext_len/chunk_size)`; número 1 con cuerpo vacío; analizador v1 separado sin degradación. |
| Nonce y presupuesto | IV `R(4) || uint64_be(contador)` de 12 bytes; contador **global monótono** entre operaciones y por clave; rango quemado tras reserva (nueva instancia continúa desde el valor persistido); reserva crash-safe con `fsync`; dos reservadores concurrentes fallan rápido; rotación antes de `2^32` con margen; invocación del commit contabilizada (reserva de N+1). |
| HKDF | `K_commit` de 32 bytes desde clave maestra; dominio `BLACKVAULT/COMMIT/v1`; `H_stream` distinto y clave maestra distinta producen claves distintas. |
| Streaming adversarial | Ida y vuelta; manipulación de chunk intermedio; truncado del último chunk y del commit; reordenamiento; duplicación; commit inválido y reutilizado; bytes añadidos tras el commit; archivo vacío `N=1` con etiqueta manipulada y byte añadido; todos los fallos de autenticidad comparten un **único mensaje uniforme**; errores de formato/cota con mensaje operativo distinto. |
| Carpetas B1 | Árbol con subdirectorios, directorio vacío, nombres Unicode y mayúsculas/minúsculas; rutas y hashes idénticos; manifiesto manipulado rechazado sin árbol ni temporales; manifiesto autenticado con `../` rechazado por re-validación de ruta; aborto determinista con hook `pre_read` (borrado) sin salida; limpieza de staging ante fallo en `pre_write`; destino existente rechazado por defecto y vía `replace=True` con respaldo documentado. |
| Compatibilidad y logs | `.enc` v1 leído y descifrado con bytes intactos y sin conversión; `.bvault` v2 reconocido por verify/info con versión, modo, `chunk_size`, `chunk_count`, `entry_count` y `metadata_len = 0`; nonce sembrado, etiqueta de commit y clave sembrada ausentes en hex y Base64 de los logs. |
| Interfaz | Menú con opciones `[10] Encrypt Folder` y `[11] Decrypt Folder`; verificación estática: la CLI no importa criptografía ni `core/`. |

## 5. Estado de condiciones de Seguridad

Esta acta registra **evidencia de ejecución con el código del producto**, pero **no cierra** por sí misma F-03, F-04, F-05, F-07, C-01, C-03, C-04, C-06, C-07 ni C-08: el cierre compete a QA y Seguridad, y la puerta F1-05 sigue siendo competencia del CO. La barrera de producto permanece activa (`STREAMING_APPROVED = False`).

## 6. No ejecutado

- Cifrado del directorio real de 1.3 GB / 708 archivos (prohibido por el encargo).
- Medición de RSS con `/usr/bin/time -l` sobre 1.3 GB (CA-V11-07/13): los casos de esta batería usan datos sintéticos pequeños y no permiten afirmar ese valor observado.
- Prueba de crash real del sistema operativo durante la promoción: se cubre la limpieza de temporales y el hook determinista, no un crash de proceso.
- Commit, push o publicación: no realizados.

---

## 7. Ciclo de correccion 1 (H-1..H-7, QA-01/03/04)

**Fecha:** 2026-11-27 (CST, UTC-06:00). **Rol:** Senior Backend Engineer — Departamento de Ingeniería.
**Régimen:** se aplicaron correcciones de código y tests. NO se modificaron las actas de revisión (`V11-CODE-REVIEW.md`, `V11-QA-REPORT.md`), la spec ni `DECISIONS.md`. NO se hizo commit ni publicación. NO se leyó, cifró ni modificó `<HOME>/Downloads/Photos/Photos-1-001`: todas las mediciones usan datos sintéticos en `tmp_path`.

### 7.1 Hallazgos corregidos

| ID | Corrección aplicada | Evidencia |
|---|---|---|
| H-1 | `verify_v2(data, key, key_id)` ejecuta `core.streaming.authenticate_stream_bytes`, la misma lógica de autenticación del descifrado, y descarta el plaintext; `valid=True` solo tras verificar todas las etiquetas y el `commit_tag`. `VerificationService` pasa la clave. | `test_h1_tampered_ciphertext_is_rejected_by_verification_service` (byte de ciphertext manipulado → `AuthenticationError` en [06] y en el servicio). |
| H-2 | Motor de streaming con iterador de chunks y sumidero incremental; `StreamBodyReader` lee un registro a la vez; `encrypt_stream_to_file`/`decrypt_stream_to_file` hacen E/S real por chunk y promueven solo tras verificar todo. `FolderService` serializa el manifiesto por entradas (`iter_manifest`), hashes en 1ª pasada y contenido en flujo de 2ª pasada, sin `contents` ni `join` del volumen. `AtomicTreeWriter.write_file_stream` escribe el árbol por chunks. | Medición §7.3 + batería §7.2. |
| H-3 | Eliminada la comprobación temprana del contador del nonce (campo cubierto por AAD). `UnsupportedFormatError` queda reservado a campos estructurales/de cota NO cubiertos por el AAD; el contador manipulado converge en `AuthenticationError`. | Case añadido a `test_all_authenticity_failures_share_one_message`. |
| H-4 | `FolderService._require_approval()` en la frontera, antes de `walk_folder`, `read_source` y cualquier lectura; con barrera baja no hay E/S ni hashing del árbol. | `test_h4_barrier_blocks_before_walking_or_hashing`. |
| H-5 | `shutil.disk_usage` con `OSError` ahora falla cerrado (`UnsupportedFormatError`). | `test_h5_disk_usage_error_fails_closed`. |
| H-6 | `InvalidFormatError.default_message` neutral: «El archivo no tiene un formato de cifrado válido.». | Batería §7.2 (sin regresiones). |
| H-7 | Estado del contador con temporal en el mismo directorio, `fsync`, `os.replace` y `fsync` de directorio. | `test_nonce_state_is_persisted_atomically`. |
| QA-03 | `settings.VERSION = "1.1.0"` (y `__version__` coherente). | `VERSION=1.1.0` en §7.4. |
| QA-04 | `StreamingNotApprovedError` describe el estado de la aprobación pendiente de v1.1; ya no afirma «no está implementado en v1». | Batería §7.2. |

### 7.2 Salida real de pytest

```console
$ .venv/bin/python -m pytest -q
..................................................................ss.... [ 62%]
...............................................                              [100%]
=========================== short test summary info ============================
SKIPPED [1] tests/unit/test_streaming.py:11: pendiente de aprobación de Seguridad
SKIPPED [1] tests/unit/test_streaming.py:16: pendiente de aprobación de Seguridad
113 passed, 2 skipped in 6.02s
EXIT=0
```

Las **108 pruebas de la batería previa siguen pasando**; los 2 SKIP originales conservan su motivo. Se añadieron 5 pruebas (H-1, H-4, H-5, H-7 y escalado de memoria) y se amplió con un caso la prueba de mensajes uniformes (H-3): 108 + 5 = **113**.

### 7.3 Medición real de memoria — H-2 / QA-01

Comando: `.venv/bin/python -m pytest -q -s tests/unit/test_v11_streaming_memory.py`. Cada volumen se mide en un **subproceso limpio** para que `ru_maxrss` (pico del proceso) no arrastre la medición anterior. Barrera conmutada solo en memoria del subproceso; `chunk_size = 1 MiB` en ambos casos; ida y vuelta completa por contenedor `.bvault`.

```console
[MEDICIÓN RSS REAL] 16 MiB: 37.3 MiB | 64 MiB: 37.3 MiB | delta: -0.0 MiB (volumen x4, chunk_size=1 MiB)
.
1 passed in 1.69s
```

**Valor observado:** 37,3 MiB de RSS pico para 16 MiB y 37,3 MiB para 64 MiB; incremento ≈ 0 MiB al cuadruplicar el volumen. La cota escrita de RNF-14 (`4 × chunk_size + 64 MiB = 68 MiB`) **no se excede en los volúmenes medidos** y el crecimiento es constante, no lineal: el mecanismo de materialización del volumen que motivó QA-01 (5375 MiB medidos por QA con 1,3 GiB) ha desaparecido. La sobrecarga observada corresponde al intérprete y a `cryptography`, no a los datos.

**No ejecutado en este ciclo:** medición con 1,3 GiB sintético. Por tanto **no se afirma** aquí que la cota de 68 MiB se cumpla a 1,3 GiB; la verificación formal de CA-V11-07 sigue requiriendo esa medición. Recomendación al CTO/PM: conservar el umbral de 68 MiB y validarlo con la batería de 1,3 GiB antes de dar por cerrada C-03; la evidencia disponible (RSS plano en un rango ×4) es compatible con un modelo O(chunk_size).

### 7.4 Barrera y estado verificado

```console
$ PYTHONPATH=src .venv/bin/python -c "from blackvault.config import settings; ..."
VERSION=1.1.0
STREAMING_APPROVED=False
$ grep -n 'require_approval()' src/blackvault/core/streaming.py
42:def require_approval() -> None:
161:    require_approval()  # barrera: se ejecuta SIEMPRE antes que cualquier lógica
183:    require_approval()  # barrera intacta también en la variante de archivo
256:    require_approval()  # barrera: se ejecuta SIEMPRE antes que cualquier lógica
274:    require_approval()  # barrera intacta también en la variante de archivo
```

`require_approval()` se invoca primero en las cuatro operaciones de cifrado/descifrado. `authenticate_stream_bytes` no la invoca: verificar un contenedor existente ([06]) es solo lectura y no activa el streaming de producto. Las pruebas que conmutan la barrera lo hacen solo en memoria (`monkeypatch` / subproceso).

