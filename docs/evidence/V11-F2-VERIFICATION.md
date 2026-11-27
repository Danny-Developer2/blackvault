# BLACKVAULT v1.1 — Fase 2, Entregable 5: verificación de HKDF y batería adversarial de referencia

- **Fecha:** 2026-11-27 13:29 CST (UTC-06:00).
- **Autor:** Senior Backend Engineer — Departamento de Ingeniería (Hermes).
- **Régimen:** NO se modificó código de producto; NO se activó `src/blackvault/core/streaming.py`; NO se instaló nada; NO se publicó nada; NO se cifró el directorio real. Único archivo escrito en el repositorio: el presente acta.
- **Documentos leídos sin modificar:** `docs/reviews/V11-SEC-DESIGN-DECISION.md` (especialmente §2 y §3), `docs/spec/BLACKVAULT-V1.1-SPEC.md`, `docs/evidence/F2-VERIFICATION.md`.
- **SO:** macOS 15.8.2 (build 24H232); `Darwin MacBook-Pro-de-Ing-Juan.local 24.6.0 ... RELEASE_X86_64 x86_64`.
- **Python:** 3.14.9 (main, Oct 21 2026, 17:39:08) [Clang 23.1.3], desde `<HOME>/Desktop/BlackVault/.venv/bin/python`.
- **Versiones reales instaladas (salida literal):** `cryptography=46.0.7 PyNaCl=1.6.2 pytest=8.4.2 rich=14.2.0`. `importlib.metadata.version("cryptography")` y `cryptography.__version__` coinciden: `46.0.7`.
- **Ubicación de scripts:** se exportó `TMPDIR=<HOME>/.hermes/cache/scratch` (directorio scratch de la sesión) y se escribieron `v11_f2_probe.py` y `blackvault-v11-ref.py` **fuera del proyecto**. Ningún `.py` bajo `src/` o `tests/` fue creado o modificado.

---

## 1. API real de HKDF-Expand en cryptography 46.0.7

Objetivo: C-05 / F-02 / §2.3 del dictamen. Comprobar que la API existe, deriva 32 bytes y separa dominios por `info`.

```console
$ cd <HOME>/Desktop/BlackVault
$ .venv/bin/python $TMPDIR/v11_f2_probe.py
=== V11 F2 PRIMITIVE PROBE ===
python: 3.14.9 (main, Oct 21 2026, 17:39:08) [Clang 23.1.3 ]
platform: macOS-15.8.2-x86_64-i386-64bit-Mach-O
cryptography.__version__: 46.0.7
metadata cryptography: 46.0.7
HKDFExpand.__init__: (self, /, *args, **kwargs)
HKDFExpand.derive: (self, /, key_material)
AESGCM.__init__: (self, /, *args, **kwargs)
AESGCM.encrypt: (self, /, nonce, data, associated_data)
[1] HKDFExpand(PRK, info=b'BLACKVAULT/COMMIT/v1'...32B) -> len: 32
[1] info distinto -> len: 32
[1] longitudes 32/32: True
[1] claves distintas (info A != info B): True
[1] sha256(K_A)[:16]: 0ade2256fcb67ac5d92a2064788ae24d
[1] sha256(K_B)[:16]: 96bceaa580318ac21d3c006fe58eb064
[1] HKDF(extract+expand) len: 32 HKDFExpand API usable: True
=== END PROBE ===
$ echo $?
0
```

- API confirmada: `cryptography.hazmat.primitives.kdf.hkdf.HKDFExpand` con `algorithm=hashes.SHA256(), length=32, info=...` y `.derive(PRK)`. Las firmas se muestran como `(self, /, *args, **kwargs)` porque la clase está implementada en Rust (-binding); la llamada con argumentos por palabra clave funcionó y devolvió 32 bytes.
- `info_A = b"BLACKVAULT/COMMIT/v1" + key_id(16 B) + H_stream(32 B)`; `info_B` idéntico salvo `H_stream`. PRK sintético = `bytes(range(32))` (clave maestra simulada; `key_id` **no** se usó como material de clave). Resultado: 32 bytes en ambos casos y claves distintas (`True`).
- También disponible `HKDF` (extract+expand), con salida de 32 bytes. No se activó Argon2id ni derivación desde contraseña.
- **V-01 PASS** (HKDF-Expand importable y deriva 32 bytes). **V-02 PASS** (dominios `info` distintos producen claves distintas).

## 2. AES-256-GCM con nonce de 12 bytes y AAD

Misma ejecución real del §1, sección `[2]`:

```console
[2] key_len: 32 nonce_len: 12 aad_len: 52
[2] plaintext_len: 41 ciphertext_len(incl tag): 57
[2] roundtrip exacto: True
[2] TAMPER ciphertext: InvalidTag - 
[2] TAMPER AAD: InvalidTag - 
```

- Clave de 32 B, nonce de 12 B, AAD sintético `BVCHNK01 || H_stream || uint64_be(123) || uint32_be(41)` (52 B). El tag implícito de 16 B se confirma por aritmética: `57 = 41 + 16`.
- Ida y vuelta exacta (`True`). Un byte modificado en el ciphertext y un byte modificado en el AAD producen `InvalidTag` en ambos casos, sin entregar plaintext.
- **V-03 PASS** (ida y vuelta). **V-04 PASS** (fallo de autenticidad por ciphertext). **V-05 PASS** (fallo de autenticidad por AAD). Esto confirma de nuevo, con este acta, la selección de `cryptography` hecha en `F2-VERIFICATION.md` §5.

## 3. Batería de referencia desechable — FUERA del producto

**Script:** `$TMPDIR/blackvault-v11-ref.py` (`<HOME>/.hermes/cache/scratch/blackvault-v11-ref.py`). Implementa **solo** el modelo criptográfico: `nonce = R(32 b) || uint64_be(contador GLOBAL)` = 96 b; presupuesto `2^32` invocaciones por clave; `AAD_i = "BVCHNK01" || H_stream || uint64_be(i) || uint32_be(clen_i)`; `K_commit = HKDF-Expand(SHA-256, PRK=clave maestra, "BLACKVAULT/COMMIT/v1" || key_id || H_stream, 32)`; `M_commit = "BVCMIT01" || H_stream || uint64_be(N) || tag_N-1`; `commit_tag = AESGCM(K_commit).encrypt(nonce, b"", M_commit)` → etiqueta de 16 B con `M_commit` como AAD. Cabecera sintética de **78 bytes** con la misma aritmética de campos que §12 de la spec (no es el formato del producto). `H_stream` se usa como copia byte a byte de la cabecera leída. Todos los fallos de autenticidad emiten **un único mensaje uniforme**: `clave incorrecta o archivo manipulado`; los de formato/cota, un mensaje operativo distinto.

Verificación de aislamiento (salida real):

```console
$ grep -n 'blackvault\|streaming' $TMPDIR/blackvault-v11-ref.py
3:Modelo criptografico unicamente. NO importa blackvault. NO activa core/streaming.py.
```

Es decir: no hay `import blackvault` ni import de `src/blackvault/core/streaming.py`. La barrera del producto se inspeccionó **solo en lectura** y sigue intacta:

```console
$ grep -n -E 'require_approval|raise|def ' src/blackvault/core/streaming.py | head -20
10:def require_approval() -> None:
12:        raise StreamingNotApprovedError()
15:def encrypt_stream(*args, **kwargs):
16:    require_approval()
17:    raise StreamingNotApprovedError()
20:def decrypt_stream(*args, **kwargs):
21:    require_approval()
22:    raise StreamingNotApprovedError()
```

Comando ejecutado (salida real íntegra, 23 líneas):

```console
$ export TMPDIR=<HOME>/.hermes/cache/scratch
$ .venv/bin/python "$TMPDIR/blackvault-v11-ref.py"
=== V11 REFERENCE BATTERY (FUERA DEL PRODUCTO) ===
python: 3.14.9 | cryptography: 46.0.7
modelo: nonce=R(32b)+contador GLOBAL uint64 | presupuesto=2^32 | AAD por chunk | commit HKDF
CASE C1-NONCE     PASS  unicidad de nonce (100 chunks + 3 operaciones, contador global)
    100 chunks -> 101 nonces; 3 operaciones -> starts=[0, 101, 104]; total emitidos=111, unicos=111; roundtrip OK
CASE C2-TAMPER    PASS  manipulacion de un chunk intermedio
    1 byte flipado en chunk[2] -> rechazo uniforme (clave incorrecta o archivo manipulado)
CASE C3-TRUNC     PASS  truncado del registro de cierre
    blob truncado 10 bytes (tag de commit) -> rechazo uniforme (clave incorrecta o archivo manipulado)
CASE C4-REORDER   PASS  reordenamiento de dos chunks
    chunk[0] <-> chunk[1] -> rechazo uniforme (clave incorrecta o archivo manipulado)
CASE C5-DUP       PASS  duplicacion de un chunk
    chunk[0] duplicado -> rechazo uniforme (clave incorrecta o archivo manipulado)
CASE C6-COMMIT    PASS  commit invalido (modificado y reutilizado)
    commit_tag con 1 byte modificado -> rechazo uniforme (clave incorrecta o archivo manipulado) | commit_tag de otra operacion (misma cabecera) -> rechazo uniforme (clave incorrecta o archivo manipulado)
CASE C7-EMPTY     PASS  archivo vacio N=1 sin retorno anticipado
    N=1, clen_0=0, roundtrip vacio OK | tag_0 de archivo vacio modificado -> rechazo uniforme (clave incorrecta o archivo manipulado) | 1 byte anadido tras commit (archivo vacio) -> rechazo uniforme (clave incorrecta o archivo manipulado)
CASE C8-FORMAT    PASS  cabecera manipulada y chunk_size=0
    cabecera con 1 byte modificado -> rechazo por formato/cota (H_stream no coincide con la serializacion canonica esperada) | chunk_size=0 -> rechazo temprano (chunk_size debe ser >= 1) | cabecera chunk_size=0 -> rechazo temprano (formato/cota no soportada (version, flags, chunk_size...))
CASE C9-BUDGET    PASS  presupuesto de 2^32 invocaciones por clave
    contador=2^32-1, 2 chunks+commit -> rechazo anticipado (presupuesto 2^32 agotado: se rechaza antes de cifrar) | presupuesto verificado = 2^32 = 4294967296
TOTAL: 9/9 casos PASS
=== END BATTERY ===
$ echo $?
0
```

**Resultados por caso (referencia):**

| Caso | Resultado | Evidencia observada | Equivalente en spec |
|---|---|---|---|
| C1-NONCE | **PASS** | 100 chunks + commit = 101 nonces; tres operaciones con `starts=[0,101,104]`; 111 emitidos / 111 únicos; roundtrip OK | §2.1 del dictamen (contador global), RF-31 |
| C2-TAMPER | **PASS** | 1 byte en `chunk[2]` → mensaje uniforme | P-18 |
| C3-TRUNC | **PASS** | 10 bytes recortados del tag de commit → mensaje uniforme | P-16, P-17 |
| C4-REORDER | **PASS** | intercambio de `chunk[0]` y `chunk[1]` → mensaje uniforme | P-19 |
| C5-DUP | **PASS** | `chunk[0]` duplicado → mensaje uniforme | P-20 |
| C6-COMMIT | **PASS** | tag modificado y tag de otra operación con la misma cabecera → mensaje uniforme en ambos | P-26, F-02 |
| C7-EMPTY | **PASS** | `N=1`, `clen_0=0`, roundtrip vacío OK; tag modificado y byte añadido → rechazo | P-25, F-07 |
| C8-FORMAT | **PASS** | cabecera modificada → formato/cota; `chunk_size=0` rechazado al cifrar y al descifrar | P-23, P-24 |
| C9-BUDGET | **PASS** | con contador `2^32-1`, 2 chunks + commit → rechazo anticipado antes de emitir | F-04, §2.2 |

**Incidencias del script desechable, detectadas y corregidas antes de la ejecución final** (se documentan para no ocultar fallos; ninguna afectó al producto):

1. Primera ejecución: los 9 casos fallaron con `AssertionError: 77`. Causa: el magic `b"BVREF01"` tiene 7 bytes, por lo que la cabecera sintética medía 77 y no 78. Corrección: magic de 8 bytes `b"BVREF001"`; se volvió a ejecutar el script.
2. Segunda ejecución: 4/9 PASS. Causa: el registro de cierre almacenaba el ciphertext completo de `M_commit` (126 B) en lugar de una etiqueta de 16 B, de modo que el escaneo de registros encontraba un índice falso al final (`i=6, clen=1659131292`). Corrección: autenticar `M_commit` como AAD cifrando un mensaje vacío y almacenar solo la etiqueta de 16 B; verificación inversa con la misma construcción. Tercera ejecución: 9/9 PASS.
3. Subcaso de commit reutilizado: inicialmente se rechazaba por `H_stream` distinto (formato/cota), no por el commit. Corrección: se conservó la cabecera del propio blob forjado y se sustituyó únicamente la etiqueta de 16 B; el rechazo final fue de autenticidad uniforme, como corresponde. Cuarta y última ejecución: la mostrada arriba, 9/9 PASS.

## 4. Cotas y espacio con datos reales

No se cifró ni se escribió en el directorio objetivo; todos los comandos son de solo lectura.

```console
$ TARGET=<HOME>/Downloads/Photos/Photos-1-001
$ df -h <HOME>/Downloads
Filesystem        Size    Used   Avail Capacity iused ifree %iused  Mounted on
/dev/disk1s1      177Gi   147Gi    11Gi    93%    1.1M 119M    1%   /System/Volumes/Data
$ du -sk "$TARGET"
1322580	<HOME>/Downloads/Photos/Photos-1-001
$ du -sh "$TARGET"
1.3G	<HOME>/Downloads/Photos/Photos-1-001
$ find "$TARGET" -type f | wc -l
     708
$ find "$TARGET" -type d | wc -l ; find "$TARGET" -type l | wc -l
       1
       0
$ find "$TARGET" -type f -exec stat -f '%z %N' {} \; | sort -rn | head -1
10709740 <HOME>/Downloads/Photos/Photos-1-001/20250614_062000.heic
```

Cálculo con los valores leídos (`df -k "$TARGET" | tail -1` → Avail = 11 937 028 KiB en la medición; una repetición posterior dio 11 933 528 KiB — se usa la más conservadora):

```console
volumen_KiB=1322580 (≈1.261 GiB)
libre_KiB=11933528 (≈11.381 GiB)
2x_volumen_KiB=2645160 (≈2.523 GiB)
margen_restante_tras_2x_KiB=9288368 (≈8.858 GiB)
2x_mas_10porciento_KiB=2909676 cabe=SI
MAX_FILE_SIZE_prueba_2GiB_KiB=2097152 cabe=SI
chunk_size>=1 verificado en bateria CASE C8-FORMAT
```

- **D-01 PASS:** 2× el volumen (2 645 160 KiB) cabe en el espacio libre (11 933 528 KiB); sobran ≈8,86 GiB. Incluso 2× + 10 % (2 909 676 KiB) cabe.
- **D-02 PASS:** el valor de prueba propuesto `MAX_FILE_SIZE ≥ 2 GiB` cabe holgadamente en el volumen (no se decide aquí el valor por defecto v1.1-8).
- **D-03 PASS:** `chunk_size >= 1` validado tempranamente en el modelo (caso C8-FORMAT), tanto al cifrar como al descifrar. El directorio sigue con 708 archivos, 1 directorio, 0 enlaces simbólicos; sin cambios.

**No cubierto aquí:** limpieza de temporales en fallo/cota (P-34), decisión v1.1-8 de valores por defecto, medición de RSS (CA-V11-07/13) y ejecución real sobre el directorio.

## 5. Tabulación consolidada de resultados

| ID | Verificación | Resultado |
|---|---|---|
| V-01 | HKDF-Expand importable y deriva 32 bytes | PASS |
| V-02 | `info` distinto → clave distinta | PASS |
| V-03 | AES-256-GCM ida y vuelta (nonce 12 B + AAD) | PASS |
| V-04 | Ciphertext con 1 byte modificado → `InvalidTag` | PASS |
| V-05 | AAD con 1 byte modificado → `InvalidTag` | PASS |
| C1…C9 | Batería de referencia (9 casos, detalle en §3) | 9/9 PASS |
| D-01 | Espacio libre ≥ 2× volumen + margen | PASS |
| D-02 | Cabida de `MAX_FILE_SIZE` de prueba 2 GiB | PASS |
| D-03 | `chunk_size >= 1` validado tempranamente | PASS |

**Total: 14/14 verificaciones PASS** (2 primitivas HKDF + 3 AES-GCM + 9 batería + 3 cotas). **0 FAIL** en la ejecución final.

## 6. Conclusión: qué condiciones quedan cerradas por evidencia y cuáles no

| Condición | Estado tras esta acta | Fundamento y límite |
|---|---|---|
| **C-05** | **CERRADA por evidencia** (en este entorno) | `cryptography 46.0.7` en venv con versión fijada, macOS 15.8.2 / Python 3.14.9; API real de HKDF-Expand (§1) e ida/vuelta + fallo de autenticidad de AES-256-GCM con nonce 12 B y AAD (§2), con comando, salida y SO registrados. Queda circunscrita a la primitiva y al entorno verificados; no autoriza código. Con esto también se cierra **F-12** por evidencia (la selección de biblioteca ya estaba registrada en `F2-VERIFICATION.md`). |
| **C-03** | **PARCIAL — NO CERRADA** | Evidencia nueva: espacio libre real y cabida de 2× + margen (D-01/D-02), validación temprana de `chunk_size >= 1` y de formato/cota en el modelo (C8-FORMAT). Siguen abiertos: limpieza de temporales en fallo por cota (P-34), valores finales por defecto de `MAX_FILE_SIZE`/`MAX_CHUNK_SIZE`/`MAX_ENTRIES` (decisión v1.1-8, competencia del PM/CO), y verificación con el producto. Por tanto **F-05 continúa abierta**; F-06 sigue cerrada solo en diseño. |
| **C-04** | **NO CERRADA — evidencia de diseño únicamente** | La batería de referencia se ejecutó de verdad (9/9 PASS) **fuera del producto**, sin activar `core/streaming.py`, y sus resultados apoyan la corrección del diseño (nonce global, AAD por chunk, commit, archivo vacío, cotas). El propio dictamen §3.5 y la spec §20 exigen **revalidación con el código del producto en Fase 4 y acta de QA**; esta acta no la sustituye. En consecuencia **F-03 y F-07 siguen abiertas** (F-07 solo tiene evidencia de modelo); CA-07 y prueba 9 permanecen en SKIP. |
| **C-01** | **NO CERRADA** | El modelo demuestra que un contador global evita colisiones entre operaciones (C1-NONCE), pero la mecánica de reserva atómica crash-safe, quema de rangos, rotación anticipada y la decisión v1.1-2 siguen sin implementarse ni registrarse (F-04 abierta). |
| **C-02** | **Sin cambio** | Sigue cerrada **en diseño**; la disponibilidad de la primitiva (C-05) no equivale a la revisión de su uso en código (C-06). |
| **C-06** | **NO CERRADA** | No hay código v1.1 que revisar: parseo canónico, AAD desde bytes leídos, máscara de `flags` y ausencia de re-salida antes de verificar requieren revisión de código del producto. |
| **C-07** | **NO CERRADA** | No se registraron decisiones v1.1-2..8 ni se abrió la puerta F1-05 del CO. |
| **C-08** | **NO CERRADA** | El modelo produjo un mensaje uniforme para todas las causas de autenticidad (C2…C7), lo cual es evidencia de diseño, pero falta la **confirmación documentada en el producto**, incluida la resolución del mensaje propio de `StreamingNotApprovedError`. |

**Decisión final:** `src/blackvault/core/streaming.py` continúa sin funcionalidad y sin invocación desde CLI, servicio ni prueba. Esta acta cierra **C-05** y aporta evidencia parcial para **C-03** y **C-04**, sin cerrar estas dos últimas y sin modificar el estado de las restantes. No se instaló dependencia alguna, no se cifró el directorio real y no se publicó nada. Estado del repositorio antes y después de esta tarea: `git status --short` mostraba `M DECISIONS.md`, `M TASK_BOARD.md` y cuatro documentos `docs/` sin trackear, todos preexistentes a esta acta; el único cambio atribuible a esta tarea es la creación de este archivo.
