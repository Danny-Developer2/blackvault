# BLACKVAULT — Fase 2, Entregable 4: verificación real de bibliotecas criptográficas

- **Fecha:** 2026-11-27 (CST, UTC-06:00)
- **SO:** macOS 15.8.2 (build 24H232); kernel Darwin 24.6.0, x86_64
- **Autoridad:** CO autorizó ejecutar el plan (DECISIONS.md, sesión 2026-11-27). Verificación Fase 2, puerta F1-05 para código de producto NO se considera abierta por este acta.
- **Alcance:** SOLO entorno virtual + comandos de verificación + esta acta. **No se escribió código de producto** (ningún `.py` bajo `src/` ni en la raíz del proyecto). El script de prueba temporal reside fuera del proyecto, en `$TMPDIR` (`/Users/ing_juan/.hermes/cache/scratch/f2_verify.py`).

---

## 1. Versiones de Python disponibles (observado)

```
$ python3 -V
Python 3.15.2

$ ls -la /usr/local/bin/python3*
lrwxr-xr-x  1 root  wheel  70 Nov  3 10:24 /usr/local/bin/python3 -> ../../../Library/Frameworks/Python.framework/Versions/3.15/bin/python3
lrwxr-xr-x  1 root  wheel  77 Nov  3 10:24 /usr/local/bin/python3-config -> ../../../Library/Frameworks/Python.framework/Versions/3.15/bin/python3-config
lrwxr-xr-x  1 root  wheel  78 Nov  3 10:24 /usr/local/bin/python3-intel64 -> ../../../Library/Frameworks/Python.framework/Versions/3.15/bin/python3-intel64
lrwxr-xr-x  1 root  wheel  73 Nov  3 10:24 /usr/local/bin/python3.15 -> ../../../Library/Frameworks/Python.framework/Versions/3.15/bin/python3.15
lrwxr-xr-x  1 root  wheel  80 Nov  3 10:24 /usr/local/bin/python3.15-config -> ../../../Library/Frameworks/Python.framework/Versions/3.15/bin/python3.15-config
lrwxr-xr-x  1 root  wheel  81 Nov  3 10:24 /usr/local/bin/python3.15-intel64 -> ../../../Library/Frameworks/Python.framework/Versions/3.15/bin/python3.15-intel64
... (también python3.15t / python3t, toolchain 3.15t)

$ /opt/homebrew/bin/python3*   → NO EXISTE (directorio /opt/homebrew/bin sin entradas python)

$ /usr/bin/python3 -V
Python 3.9.6

$ BASE=$(find /Users/ing_juan/.hermes/tools -maxdepth 3 -type f -name 'python3.14' 2>/dev/null | grep -v '/venv/' | head -1); "$BASE" -V
Python 3.14.9
```

**Decisión de runtime:** se usa **Python 3.14.9** (toolchain gestionado por Hermes) porque es una versión reciente y estable con wheels verificados para todas las dependencias fijadas (la instalación real, abajo, terminó en `Successfully installed`). Python 3.15.2 se observó pero **no se usó** — al ser una liberación muy reciente no se asumió disponibilidad de wheels; Python 3.9.6 (system) tampoco se usó por ser antiguo. No se instaló nada globalmente.

## 2. Creación del entorno virtual (único)

```
$ cd /Users/ing_juan/Desktop/BlackVault
$ BASE=$(find /Users/ing_juan/.hermes/tools -maxdepth 3 -type f -name 'python3.14' 2>/dev/null | grep -v '/venv/' | head -1)
$ "$BASE" -m venv .venv
VENV CREATED

$ .venv/bin/python -V
Python 3.14.9

$ .venv/bin/python -m pip --version
pip 26.2.2 from /Users/ing_juan/Desktop/BlackVault/.venv/lib/python3.14/site-packages/pip (python 3.14)
```

## 3. Instalación con versiones fijadas

Comando real (una sola instalación, sin `--upgrade`, sin instalación global):

```
$ .venv/bin/python -m pip install --disable-pip-version-check 'cryptography==46.0.7' 'PyNaCl==1.6.2' 'pytest==8.4.2' 'rich==14.2.0'
Collecting cryptography==46.0.7
  Downloading cryptography-46.0.7-cp311-abi3-macosx_10_9_universal2.whl.metadata (5.7 kB)
Collecting PyNaCl==1.6.2
  Using cached pynacl-1.6.2-cp38-abi3-macosx_10_10_universal2.whl.metadata (10.0 kB)
Collecting pytest==8.4.2
  Downloading pytest-8.4.2-py3-none-any.whl.metadata (7.7 kB)
Collecting rich==14.2.0
  Downloading rich-14.2.0-py3-none-any.whl.metadata (18 kB)
... (dependencias: cffi 2.1.1, iniconfig 2.3.1, packaging 26.4, pluggy 1.7.0,
     pygments 2.21.0, markdown-it-py 4.3.0, mdurl 0.1.2, pycparser 3.12)
Downloading cryptography-46.0.7-cp311-abi3-macosx_10_9_universal2.whl (7.2 MB)
Using cached pynacl-1.6.2-cp38-abi3-macosx_10_10_universal2.whl (388 kB)
Installing collected packages: pygments, pycparser, pluggy, packaging, mdurl, iniconfig, pytest, markdown-it-py, cffi, rich, PyNaCl, cryptography

Successfully installed PyNaCl-1.6.2 cffi-2.1.1 cryptography-46.0.7 iniconfig-2.3.1 markdown-it-py-4.3.0 mdurl-0.1.2 packaging-26.4 pluggy-1.7.0 pycparser-3.12 pygments-2.21.0 pytest-8.4.2 rich-14.2.0
```

**No se instaló `argon2-cffi`** (decisión 3: Argon2id NO en v1). Tampoco se habilitó ninguna derivación desde contraseña.

### Versiones reales instaladas (salida literal)

```
$ .venv/bin/python -m pip show cryptography PyNaCl pytest rich | grep -E '^(Name|Version):'
Name: cryptography
Version: 46.0.7
Name: PyNaCl
Version: 1.6.2
Name: pytest
Version: 8.4.2
Name: rich
Version: 14.2.0
```

Verificación cruzada vía `importlib.metadata.version` dentro del script (sección 4): `cryptography==46.0.7`, `PyNaCl==1.6.2`, `pytest==8.4.2`, `rich==14.2.0`, `cffi==2.1.1`.

## 4. Pruebas mínimas reales (script temporal en `$TMPDIR`)

Script: `/Users/ing_juan/.hermes/cache/scratch/f2_verify.py` (FUERA del proyecto). Datos sintéticos: clave `bytes(range(32))`, AAD `b"F2-header-v1"`, plaintext `b"BLACKVAULT F2 synthetic test plaintext " + bytes([0, 255])`. Sin secretos reales.

```
$ .venv/bin/python /Users/ing_juan/.hermes/cache/scratch/f2_verify.py
=== F2 VERIFICATION SCRIPT ===
python: 3.14.9 (main, Oct 21 2026, 17:39:08) [Clang 23.1.3 ]
[a] AES-256-GCM round-trip: OK
    key_len=32 nonce_len=12 tag_len=16 plaintext_len=41 ciphertext_len=57
    exact_match: True
[b] TAMPER: OK - InvalidTag raised on 1-byte ciphertext flip
[b2] AAD TAMPER: OK - InvalidTag raised on altered AAD
[c] nonce uniqueness: OK (different=True)
[d] PyNaCl SecretBox round-trip: OK (XChaCha20-Poly1305, NOT AES-GCM)
    PyNaCl AES-GCM binding: PRESENT
[e] cryptography==46.0.7
[e] PyNaCl==1.6.2
[e] pytest==8.4.2
[e] rich==14.2.0
[e] cffi==2.1.1
=== END ===
$ echo $?
0
```

Cobertura:
- **(a)** Ida y vuelta AES-256-GCM con `cryptography.hazmat.primitives.ciphers.aead.AESGCM`: clave de 32 bytes, nonce aleatorio de 12 bytes (`os.urandom`), tag implícito de 16 bytes (`57 = 41 + 16`), comparación exacta del plaintext recuperado (`True`).
- **(b)** Detección de manipulación: un byte del ciphertext alterado (`tampered[0] ^= 0x01`) → `InvalidTag`. **(b2)** AAD/cabecera alterado → `InvalidTag` (soporta el requisito de cabecera autenticada, RF-19).
- **(c)** Dos nonce de `os.urandom(12)` difieren (`True`).
- **(d)** PyNaCl `SecretBox`: ida y vuelta correcta, **pero es XChaCha20-Poly1305; NO sustituye al requisito AES-256-GCM**.
- **(e)** Versiones reales confirmadas por `importlib.metadata.version` y `pip show`.

### Sondeo suplementario: AES-GCM en PyNaCl y Argon2id (salida literal)

```
$ .venv/bin/python - <<'PY' ... PY
=== SUPPLEMENTARY PROBE ===
nacl AES-256-GCM error: AttributeError module 'nacl.bindings' has no attribute 'crypto_aead_aes256gcm_is_available'
cryptography Argon2id API present: True (NOT enabled in v1 per decision 3)
=== END PROBE ===

$ .venv/bin/python - <<'PY' ... PY   # llamada directa al binding presente
attr: <function crypto_aead_aes256gcm_encrypt at 0x109a564b0>
call error: UnavailableError Construction requires hardware acceleration
```

Hallazgo relevante: PyNaCl 1.6.2 **expone** el símbolo de bajo nivel `crypto_aead_aes256gcm_encrypt`, pero al invocarlo falla con `UnavailableError: Construction requires hardware acceleration` y **no expone** `crypto_aead_aes256gcm_is_available`. Es decir: en este entorno la vía AES-GCM de PyNaCl no es utilizable, además de ser una API cruda sin la abstracción AEAD que gestiona etiqueta/autenticación. `cryptography` 46.0.7 sí contiene la API `Argon2id`, pero permanece **deshabilitada** conforme a la decisión 3 (no se instaló `argon2-cffi`).

## 5. Veredicto

**BIBLIOTECA SELECCIONADA para AES-256-GCM = `cryptography` (versión fijada `46.0.7`, API `cryptography.hazmat.primitives.ciphers.aead.AESGCM`).**

Justificación, basada en evidencia real de este acta:
1. Cumple el requisito exacto BRIEF §5 / RF-01: AES-256-GCM con clave de 256 bits, nonce aleatorio de 96 bits por operación y etiqueta de 16 bytes; ida y vuelta exacta verificada (a).
2. Autenticación verificada de cuerpo (b) **y de AAD/cabecera** (b2), con `InvalidTag` en ambos casos, sin entregar plaintext.
3. Nonce único confirmado por RNG del SO (c).
4. API de alto nivel: la etiqueta se gestiona dentro de `encrypt`/`decrypt`, sin implementación propia de GCM (RNF-01).
5. Primera opción propuesta en la decisión 4 del SPEC y en CTO-ARCHITECTURE §4; la versión fijada quedó registrada y reproducible.

**Por qué se descarta `PyNaCl` para el requisito específico AES-256-GCM:** su primitiva de alto nivel `SecretBox` es XChaCha20-Poly1305 (verificada en (d)), que **no es AES-GCM** y por tanto incumple BRIEF §5 / RF-01 tal como está escrito. Aunque el sondeo mostró un binding crudo `crypto_aead_aes256gcm_encrypt`, su invocación real falló con `UnavailableError: Construction requires hardware acceleration` y no hay helper de disponibilidad; añadiría una segunda dependencia sin cubrir mejor el requisito. Queda como comparativa documentada, **no como biblioteca del núcleo**.

**Estado de las demás candidatas:** `pytest==8.4.2` y `rich==14.2.0` quedan verificadas como instalables en el mismo venv (no se ejecutó aquí una prueba de render de Rich; eso pertenece a la verificación de presentación). `argon2-cffi`: NO instalada, fuera de v1 por decisión 3. Empaquetado: sin verificar, condicionado a decisión 2 (no se construyó ejecutable).

## 6. Regla de gobernanza y cambios

- Instalaciones: **solo** en `/Users/ing_juan/Desktop/BlackVault/.venv`. Ninguna instalación global.
- Archivos de proyecto modificados/creados: **únicamente** `.venv/` y `docs/evidence/F2-VERIFICATION.md`. No se crearon módulos `.py` de producto ni `pyproject.toml`. No se hicieron commit/push ni publicación.
- Limitaciones declaradas: macOS x86_64 es el único SO verificado; Linux/Windows y el formato streaming siguen pendientes (decisiones 2 y 5). Este acta cierra el entregable 4; **no** autoriza escribir código de producto.
