# BLACKVAULT — Manual de instalación desde entorno limpio

Este manual describe cómo reconstruir el entorno de ejecución de BLACKVAULT 1.0.0 partiendo de un directorio sin entorno virtual. Los comandos y versiones son los registrados en `docs/evidence/F2-VERIFICATION.md` §2-§3. Todo se instala dentro de `.venv/`; no se realizan instalaciones globales.

## 1. Requisitos del sistema

- macOS 15.8.2 (entorno verificado; kernel Darwin 24.6.0, x86_64).
- Acceso a un intérprete Python 3.14.9. En este entorno `python3` en `PATH` es 3.15.2 y `/usr/bin/python3` es 3.9.6; se usa el toolchain gestionado por Hermes, Python 3.14.9 (`F2-VERIFICATION.md` §1).
- Terminal con soporte ANSI; si no lo tiene, las opciones admiten `NO_COLOR=1`.
- Sin conexión de red requerida por el producto; la instalación inicial necesita acceso a los wheels de PyPI.

## 2. Obtener el código y situarse en el directorio

```bash
cd /Users/ing_juan/Desktop/BlackVault
ls -la
```

El directorio debe contener `src/blackvault/`, `tests/`, `pyproject.toml` y `docs/`. La ruta definitiva del proyecto quedó registrada en `DECISIONS.md` §22.

## 3. Crear el entorno virtual

```bash
BASE=$(find /Users/ing_juan/.hermes/tools -maxdepth 3 -type f -name 'python3.14' 2>/dev/null | grep -v '/venv/' | head -1)
"$BASE" -m venv .venv
.venv/bin/python -V
```

Salida esperada: `Python 3.14.9`. Si `python3.14` está en `PATH`, puede sustituirse todo por `python3.14 -m venv .venv`. Compruebe también pip:

```bash
.venv/bin/python -m pip --version
```

En la verificación real se registró `pip 26.2.2 from .../blackvault/.venv/lib/python3.14/site-packages/pip (python 3.14)` (`F2-VERIFICATION.md` §2).

## 4. Instalar dependencias con versiones fijadas

```bash
.venv/bin/python -m pip install --disable-pip-version-check \
  'cryptography==46.0.7' 'PyNaCl==1.6.2' 'pytest==8.4.2' 'rich==14.2.0'
```

Esta es la instalación única ejecutada en Fase 2: sin `--upgrade` y sin instalación global. Se instalan como transitivas `cffi==2.1.1`, `iniconfig==2.3.1`, `packaging==26.4`, `pluggy==1.7.0`, `pygments==2.21.0`, `markdown-it-py==4.3.0`, `mdurl==0.1.2` y `pycparser==3.12` (`F2-VERIFICATION.md` §3). No se instala `argon2-cffi`: Argon2id no se habilita en v1 (decisión 3).

Nota: `pyproject.toml` declara dependencias fijadas (`cryptography==46.0.7`, `rich==14.2.0`, `PyNaCl==1.6.2` y `pytest==8.4.2` en `dev`). `pip install .` reconstruye el entorno; el comando explícito anterior sirve para verificar versiones.

## 5. Verificar la instalación

```bash
.venv/bin/python -m pip show cryptography PyNaCl pytest rich | grep -E '^(Name|Version):'
```

Salida esperada (`F2-VERIFICATION.md` §3):

```text
Name: cryptography
Version: 46.0.7
Name: PyNaCl
Version: 1.6.2
Name: pytest
Version: 8.4.2
Name: rich
Version: 14.2.0
```

La verificación cruzada realizada en Fase 2 mediante `importlib.metadata.version` dentro del script de prueba confirmó las mismas cuatro versiones y `cffi==2.1.1` (`F2-VERIFICATION.md` §3). Para el uso cotidiano bastan `pip show` y `.venv/bin/python -V`.

## 6. Comprobar el arranque de la CLI

```bash
PYTHONPATH=src .venv/bin/python -m blackvault
```

En el menú, introduzca `00` y pulse Enter para salir. Debe aparecer el banner ASCII, el panel de estado y `Sesión finalizada. BLACKVAULT.`. `PYTHONPATH=src` es obligatorio: sin él aparece `No module named blackvault` (`docs/reviews/QA-REPORT.md` OBS-02). Para terminales sin ANSI:

```bash
NO_COLOR=1 PYTHONPATH=src .venv/bin/python -m blackvault
```

## 7. Ejecutar la batería de pruebas

```bash
PYTHONPATH=src .venv/bin/python -m pytest
```

Evidencia FINAL: `docs/evidence/F3-TESTS.md` §7 registra `55 collected`, `53 passed, 2 skipped` (vuelto a ejecutar por el orquestador tras el ciclo 2). La auditoría inicial de QA registró `36 collected`, `34 passed, 2 skipped` (`docs/reviews/QA-REPORT.md` §1 y V-05). Los dos SKIP son de `tests/unit/test_streaming.py` y llevan el motivo «pendiente de aprobación de Seguridad».

La ejecución de pruebas genera entradas en `logs/blackvault.log`; eso es esperado y forma parte de la prueba 12 (no exposición de claves en logs).

## 8. Configuración del entorno después de la instalación

| Variable | Finalidad | Valor por defecto |
|---|---|---|
| `BLACKVAULT_KEYSTORE` | Directorio del almacén de claves | `~/.blackvault/keys` |
| `NO_COLOR=1` | Desactiva ANSI en la presentación | ANSI activo si la terminal lo soporta |

El almacén se crea con permisos restrictivos en Unix (`0600` para archivos de clave). La ubicación se muestra en la opción `[09]` del menú (`src/blackvault/config/settings.py`). No se requiere base de datos ni servicio externo.

## 9. Resolución de incidencias

- **`No module named blackvault`**: falta `PYTHONPATH=src` o no se está en la raíz del proyecto.
- **`python: command not found` al crear el venv**: el intérprete 3.14.9 no está en `PATH`; use el `BASE=$(find ...)` del apartado 3 o ajuste la ruta a su toolchain.
- **Fallo de instalación de `cryptography`**: compruebe que usa Python 3.14.9 y que el wheel `cp311-abi3-macosx_10_9_universal2` está disponible; no intente compilar desde fuente sin autorización.
- **`Versión de formato no soportada (2); se requiere la versión 1`**: el archivo `.enc` no corresponde a v1; no se degrada automáticamente (CA-14).
- **Error `El archivo supera el límite documentado de 64 MiB`**: comportamiento previsto hasta que Seguridad apruebe el streaming (decisión 5).

## 10. Gobernanza

No publique, haga commit ni push sin autorización del CO. No modifique archivos fuera de este directorio, no instale dependencias globales y no incluya claves ni secretos en logs, reportes ni configuración. Consulte `README.md`, `DECISIONS.md` y `BLOCKERS.md`.
