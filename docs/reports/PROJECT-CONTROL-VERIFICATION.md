# BLACKVAULT — Verificación final independiente (Control de Proyectos, F6-01)

- **Documento:** `docs/reports/PROJECT-CONTROL-VERIFICATION.md`
- **Rol:** Project Control & Reporting Analyst — Departamento de Ingeniería (Hermes). No dirige ni aprueba cambios: contrasta lo reportado con lo comprobable.
- **Fecha:** 2026-11-27 (CST, UTC-06:00). **SO observado:** macOS 15.8.2, x86_64.
- **Régimen:** SOLO LECTURA sobre código, pruebas y actas existentes. **Único archivo creado en el proyecto: el presente acta.** No se corrigió ningún documento, código ni prueba.
- **Leído:** `docs/spec/BRIEF.md` §12-§14 (y §13), `PROJECT_STATUS.md`, `TASK_BOARD.md`, `DECISIONS.md`, `BLOCKERS.md`, `docs/evidence/F2-VERIFICATION.md`, `docs/evidence/F3-TESTS.md` (§3, §6, §7), `docs/reviews/QA-REPORT.md`, `docs/reviews/SEC-FORMAT-REVIEW.md`, `docs/reviews/CODE-REVIEW.md`, `docs/reviews/CODE-REVIEW-CYCLE1.md`, `docs/reviews/SEC-CODE-REVIEW.md`, `docs/reviews/SEC-CYCLE2-VERIFY.md`, `README.md`, `CHANGELOG.md`, `docs/INSTALL.md`, `docs/USER-MANUAL.md`, `docs/ARCHITECTURE.md`, `docs/KEY-BACKUP-RECOVERY.md`, `docs/SECURITY-LIMITATIONS.md`, `docs/plan/PM-EXECUTION-PLAN.md`, `docs/design/F2-STREAMING-FORMAT.md`, `docs/spec/BLACKVAULT-SPEC.md`, `pyproject.toml` y código bajo `src/`.

**Resultado de conteo:** 16 entregables documentales comprobados en disco (9 del CO + 7 de Fase 5): **12 `terminado_verificado`, 4 `terminado_no_verificado` por texto obsoleto/contradictorio**. No hay entregables `pendientes` ni `bloqueados` en ese conjunto. El código y la batería de pruebas están verificados por ejecución real.

---

## 1. Verificación 1 — salida real de pytest

Comando ejecutado literalmente en `/Users/ing_juan/Desktop/BlackVault`:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q
```

Salida real (sin reconstrucción ni edición):

```text
.....................................................ss                  [100%]
=========================== short test summary info ============================
SKIPPED [1] tests/unit/test_streaming.py:11: pendiente de aprobación de Seguridad
SKIPPED [1] tests/unit/test_streaming.py:16: pendiente de aprobación de Seguridad
53 passed, 2 skipped in 3.80s
PYTEST_EXIT=0
```

- **Recolectadas:** 55 (53 pasadas + 2 omitidas). **Fallidas:** 0. **Código de salida:** 0.
- Coincide exactamente con `docs/evidence/F3-TESTS.md` §7 (55 recolectadas, 53 pasadas, 0 fallidas, 2 SKIP; líneas 136-140) y con `docs/reviews/SEC-CYCLE2-VERIFY.md` §3 (53/2 en copia aislada).
- Los 2 SKIP son los previstos: `tests/unit/test_streaming.py:11` y `:16`, motivo «pendiente de aprobación de Seguridad». No se ejecutó streaming ni simulación de bloques.
- `find tests/evidence/darwin -mindepth 1 -maxdepth 1 -type d | wc -l` → **55** directorios de evidencia por caso, coherentes con las 55 pruebas recolectadas.
- **Efecto lateral declarado:** el hook `tests/conftest.py` escribe `tests/evidence/darwin/` y la aplicación escribe `logs/blackvault.log` durante la suite. La ejecución exigida por esta verificación produjo/escribió esos artefactos; **no se modificaron fuentes, pruebas ni actas existentes**.

## 2. Verificación 2 — módulos y CLI

- `find src -name '*.py' | wc -l` → **47 archivos Python** bajo `src/blackvault/` (`__main__.py`, `cli/` con `menu.py`, `banner.py`, `commands/` —10 comandos—, `services/`, `core/`, `keys/`, `files/`, `integrity/`, `config/`, `errors/`, `logging/`).
- Arranque real: `printf '00\n' | PYTHONPATH=src .venv/bin/python -m blackvault` → **rc=0**, sin traceback. Salida observada (extracto literal):

```text
             BLACKVAULT SECURITY TOOL
                 FILE ENCRYPTION SYSTEM
╭───────────────────────── SYSTEM STATUS ─────────────────────────╮
│ Versión 1.0.0  ·  Formato .enc v1  ·  AES-256-GCM               │
│ Almacén de claves: /Users/ing_juan/.blackvault/keys             │
│ Streaming: PENDIENTE DE REVISIÓN DE SEGURIDAD (no implementado) │
╰─────────────────────────────────────────────────────────────────╯
MENÚ PRINCIPAL
  [01] Encrypt File        [02] Decrypt File      [03] Generate Encryption Key
  [04] Import Encryption Key   [05] Export / Backup Key   [06] Verify Encrypted File
  [07] File Information    [08] Key Information   [09] Security Configuration
  [00] Exit
› Seleccione una opción [00-09]:  Sesión finalizada. BLACKVAULT.
```

(El menú real se imprime una opción por línea; aquí se agrupa para economía de espacio. Las diez entradas `00`-`09` están presentes y el estado de streaming coincide con `SEC-FORMAT-REVIEW.md` §1.2.)

- La CLI no importa primitivas criptográficas: `grep -rn 'KeyStore' src/blackvault/cli/` → **0 coincidencias**; `cli/menu.py:5-14` importa solo `errors/`, `logging/`, `services/` y módulos de `cli/`. Esto confirma que H-05 está corregido en código.

## 3. Tablas de entregables

Convención: `terminado_verificado` = existe y su contenido fue contrastado con evidencia real; `terminado_no_verificado` = existe pero contiene afirmaciones contradictorias con el estado verificado (se identifica el índice de inconsistencia); `pendiente` / `bloqueado` = no existe o no puede cerrarse.

### 3.1 Nueve entregables exigidos por el CO (BRIEF §12)

| # | Entregable (BRIEF §12) | Ubicación / evidencia | Estado |
|---|---|---|---|
| 1 | Especificación de 22 secciones | `docs/spec/BLACKVAULT-SPEC.md`, 475 líneas, 22 secciones numeradas verificadas (`## 1.` … `## 22.`) | terminado_verificado |
| 2 | Arquitectura propuesta | `docs/spec/BLACKVAULT-SPEC.md:165` §10.1; `docs/reviews/CTO-ARCHITECTURE.md:40` §2 | terminado_verificado |
| 3 | Estructura de directorios | `docs/spec/BLACKVAULT-SPEC.md:174` §10.2; `CTO-ARCHITECTURE.md:86` §3; `docs/ARCHITECTURE.md` §3 | terminado_verificado |
| 4 | Selección justificada de bibliotecas | `docs/evidence/F2-VERIFICATION.md` §3/§5: `cryptography` 46.0.7, salida real y veredicto; antes PARCIAL en spec:189-193 | terminado_verificado |
| 5 | Modelo de amenazas | `docs/spec/BLACKVAULT-SPEC.md:250` §15.1; `CTO-ARCHITECTURE.md:188` STRIDE; `SEC-FORMAT-REVIEW.md` §2 | terminado_verificado |
| 6 | Estrategia de gestión de claves | `docs/spec/BLACKVAULT-SPEC.md:265` §15.2; `CTO-ARCHITECTURE.md:255` §7; `DECISIONS.md:27` | terminado_verificado |
| 7 | Plan de pruebas | `docs/spec/BLACKVAULT-SPEC.md:329` §19; `docs/plan/PM-EXECUTION-PLAN.md:194` §5; batería ejecutada (§1 de este acta) | terminado_verificado |
| 8 | Riesgos identificados | `docs/spec/BLACKVAULT-SPEC.md:284` §16; `PM-EXECUTION-PLAN.md:229` §6; `CTO-ARCHITECTURE.md:292` §8 | terminado_verificado |
| 9 | Estimación de fases y entregables | `docs/spec/BLACKVAULT-SPEC.md:392` §21; `PM-EXECUTION-PLAN.md:148` §4 | terminado_verificado |

### 3.2 Documentos de Fase 5

| Documento | Evidencia de existencia / contenido | Estado |
|---|---|---|
| `README.md` | 170 líneas; 9 apartados CA-10; cifras finales correctas en :138; R-01 y R-02 corregidos en :47 y :96 | terminado_verificado |
| `docs/INSTALL.md` | 110 líneas; cifras correctas en :87; **:46 contradice `pyproject.toml:6-13`** | terminado_no_verificado (I-1) |
| `docs/USER-MANUAL.md` | 115 líneas; recetas 1-8; **:51 y :95 describen hallazgos ya cerrados** | terminado_no_verificado (I-2, I-6) |
| `docs/ARCHITECTURE.md` | 83 líneas; capas y árbol conformes; **:39 describe H-05 como pendiente** | terminado_no_verificado (I-5) |
| `docs/KEY-BACKUP-RECOVERY.md` | 106 líneas; R-02/R-03/R-04 corregidos en :58, :95, :104; ejemplo de :51 marcado como ficticio | terminado_verificado |
| `docs/SECURITY-LIMITATIONS.md` | 76 líneas; cifras correctas en :10 y :65; **:41-61 y :72 mantienen H-01..H-17 «pendiente de confirmación»** | terminado_no_verificado (I-4) |
| `CHANGELOG.md` | 45 líneas; cifras correctas en :32; **:27, :35, :42-44 describen el estado previo a los ciclos 1 y 2** | terminado_no_verificado (I-1, I-3) |

### 3.3 Hitos y actas de gobernanza

| Hito | Evidencia verificada | Estado |
|---|---|---|
| F1-01..F1-05 | Spec 475 líneas, BA, CTO, plan PM y aprobación del CO registrada en `DECISIONS.md:9` / `PROJECT_STATUS.md:16` | terminado_verificado |
| F2-01..F2-03 | `F2-VERIFICATION.md`, `F2-STREAMING-FORMAT.md`, `SEC-FORMAT-REVIEW.md` (streaming bloqueado) | terminado_verificado |
| F3-01 | 47 módulos, CLI 00-09 y suite reproducible (§1 y §2) | terminado_verificado |
| F4-01 QA | `QA-REPORT.md` §7: APROBADO CON CONDICIONES, 27 PASS / 0 FAIL / 2 SKIP / 1 BLOQUEADO | terminado_verificado |
| F4-02 / F4-03 (revisiones iniciales) | `CODE-REVIEW.md` RECHAZADO y `SEC-CODE-REVIEW.md` APROBADO CON CONDICIONES; ámbitos históricos, cerrados por F4-05 y F4-07 | terminado_verificado (con cierre posterior) |
| F4-04..F4-07 | `F3-TESTS.md` §6-§7, `CODE-REVIEW-CYCLE1.md` (17/17 CORREGIDO), `SEC-CYCLE2-VERIFY.md` (S-01/S-02 CERRADOS), 53/2 reproducido | terminado_verificado |
| F5-01 | Documentos presentes, pero 4 con texto obsoleto (§3.2) | terminado_no_verificado |
| F6-01 | Este acta | terminado_verificado |

## 4. Verificación 4 — coherencia de cifras

| Fuente | Cifra citada | Cifra comprobable | Resultado |
|---|---|---|---|
| `docs/evidence/F3-TESTS.md:140` (§7) | 55 recolectadas, 53 pasadas, 2 SKIP | `53 passed, 2 skipped`, rc=0 (§1) | coincide |
| `README.md:138` | 55 recolectadas, 53 pasadas, 2 omitidas | ídem | coincide |
| `docs/INSTALL.md:87` | 55 collected, 53 passed, 2 skipped | ídem | coincide |
| `CHANGELOG.md:32` | 55 collected, 53 passed, 2 skipped | ídem | coincide |
| `docs/SECURITY-LIMITATIONS.md:10,65` | 53 passed, 2 skipped / 55 collected | ídem | coincide |
| `docs/reviews/SEC-CYCLE2-VERIFY.md:63-67` | 53 passed, 2 skipped | ídem | coincide |

Las cifras `36/34/2` (Fase 3) y `51/49/2` (ciclo 1) son **históricas**, están fechadas en sus actas y no contradicen el recuento final. Tampoco son contradicción abierta el `RECHAZADO` del `CODE-REVIEW.md` original, la frase «no existe README» de `QA-REPORT.md:106` (OBS-02, emitido antes de la Fase 5) ni «no existe `CODE-REVIEW-CYCLE1.md`» de `SEC-CODE-REVIEW.md:11`: son estados cronológicos superados por actas posteriores, no afirmaciones vigentes.

## 5. Verificación 5 — contradicción entre actas

**Contradicción de dictámenes: NO hay abierta.** Comprobado:

- `CODE-REVIEW-CYCLE1.md:16-18` eleva el veredicto a **APROBADO CON CONDICIONES**, con 17/17 hallazgos CORREGIDO, 0 PARCIAL, 0 ABIERTO; R-01..R-05 son inconsistencias documentales no bloqueantes y R-06 es informativo. En los archivos que el acta cita, R-01 (`README.md:47`), R-02 (`README.md:96`, `KEY-BACKUP-RECOVERY.md:58`), R-03 (`KEY-BACKUP-RECOVERY.md:95`), R-04 (`KEY-BACKUP-RECOVERY.md:104`) y R-05 (`F3-TESTS.md:94`) aparecen corregidos.
- `SEC-CYCLE2-VERIFY.md:10-14` declara **S-01 y S-02 CERRADOS** con sondas propias y `pytest` 53/2; `SECURITY-LIMITATIONS` y `PROJECT_STATUS` no registran un dictamen de seguridad en contra vigente.
- Streaming sigue **bloqueado y no invocado**: `SEC-FORMAT-REVIEW.md` §1.2, `SEC-CODE-REVIEW.md` §1 y §3 punto 7, `SEC-CYCLE2-VERIFY.md:14,44-48`, banner de la CLI y los 2 SKIP reproducidos en §1 de este acta. Coherente.

**Sí hay inconsistencias documentales abiertas** (texto no actualizado en documentos posteriores a las actas de cierre). Se listan en §7 y son objeto de la recomendación de §9. No cambian los dictámenes de QA/Seguridad/Code Reviewer, pero impiden declarar «documentación completa y verificada» sin reservas.

## 6. Verificación 6 — gobernanza, secretos y publicación

- **Repositorio:** `git status` → `fatal: not a git repository (or any of the parent directories): .git` (rc=128); `git rev-parse --is-inside-work-tree` → mismo resultado; `ls -ld .git` → `No such file or directory`. **No hay commit, push, rama ni remoto.** Coherente con `DECISIONS.md` y `BLOCKERS.md`.
- **Secretos:** escaneo de cadenas Base64 largas (≥40 caracteres) en `docs/`, `src/`, `tests/`, raíz y `pyproject.toml`: 60 candidatos, todos atribuibles a rutas del sistema, hashes SHA-256 documentales o ejemplos. Escaneo específico de Base64 con `=` final (≥43 chars) y hex de 64: `docs/KEY-BACKUP-RECOVERY.md:51` (ejemplo explícitamente etiquetado «valores ficticios y no reales») y `QA-REPORT.md:47` (hash SHA-256 público); **`logs/blackvault.log`: 0 coincidencias**. No se encontró material de clave real en la documentación ni en los registros.
- **Estado de decisiones críticas:** sin autorización de publicación; los puertos Docker `0.0.0.0` siguen registrados como riesgo de infraestructura, no del producto (`DECISIONS.md:28,34`; `README.md:155`).

## 7. Inconsistencias encontradas

| ID | Severidad | Evidencia | Descripción |
|---|---|---|---|
| I-1 | MEDIA (documental, CA-10) | `docs/INSTALL.md:46`, `CHANGELOG.md:43` vs `pyproject.toml:6-13`, `README.md:47`, `CODE-REVIEW-CYCLE1.md:79` (R-01) | Afirman que `pyproject.toml` no tiene `dependencies` fijadas y que `pip install .` no basta. Falso en el estado actual: sí las tiene y el propio README dice lo contrario. R-01 se corrigió en README, pero quedó en INSTALL y CHANGELOG. |
| I-2 | BAJA (documental) | `CHANGELOG.md:27`, `docs/USER-MANUAL.md:95` vs `F3-TESTS.md` §6, `CODE-REVIEW-CYCLE1.md:80` (R-02) | «El desarrollador está corrigiendo H-01 en paralelo» / «mientras no esté cerrado». H-01 está corregido y verificado con prueba real. |
| I-3 | MEDIA (documental) | `CHANGELOG.md:35,42,44` vs `CODE-REVIEW-CYCLE1.md:16-18,92`, `tests/evidence/darwin/` (55 dirs), `F3-TESTS.md` §6 | CHANGELOG solo registra el `RECHAZADO` inicial y da por pendientes H-02, H-08 y H-09, sin consignar el cierre de los ciclos 1 y 2 ni los 17/17 hallazgos corregidos. |
| I-4 | MEDIA (documental) | `docs/SECURITY-LIMITATIONS.md:41-61,68,72` vs `CODE-REVIEW-CYCLE1.md` (mtime 11:03:51) y `SECURITY-LIMITATIONS.md` (11:09:07) | Mantiene H-01..H-17 como «CORREGIDO … pendiente de confirmación» y exige «una nueva revisión» que ya existe y está fechada antes de este documento. |
| I-5 | BAJA (documental) | `docs/ARCHITECTURE.md:39` vs `cli/menu.py:5-14`, `CODE-REVIEW-CYCLE1.md` (H-05) | Dice que `cli/menu.py` importa `KeyStore` directamente y que H-05 sigue pendiente. En el código actual no hay import de `KeyStore` en `cli/`. |
| I-6 | BAJA (documental) | `docs/USER-MANUAL.md:51` vs `src/blackvault/errors/exceptions.py:90`, `F3-TESTS.md` §6 (H-06) | Describe «un mensaje de truncado» diferenciado; el código iguala `TruncatedFileError = AuthenticationError`. Es el mismo residual R-03 que sí se corrigió en KEY-BACKUP-RECOVERY. |
| I-7 | MEDIA (control de estado) | `PROJECT_STATUS.md:3,19,22-23` vs `PROJECT_STATUS.md:16`, `TASK_BOARD.md:19-22`, `SEC-CYCLE2-VERIFY.md:12-14` | El encabezado sigue diciendo «Fase 1 … pendiente de aprobación del CO» (contradiciendo su propia línea 16), la Fase 4 «EN CURSO» con S-01/S-02 abiertos y el «Próximo paso: cerrar el ciclo 1». Estado superado. |
| I-8 | BAJA (control de estado) | `TASK_BOARD.md:15-16` vs `TASK_BOARD.md:18,20` | F4-02 y F4-03 conservan `terminado_revision` con los dictámenes originales, sin consolidar los cierres de F4-05/F4-07. No contradicen los dictámenes, pero dificultan la trazabilidad del estado final. |
| I-9 | INFORMATIVA (histórico) | `docs/plan/PM-EXECUTION-PLAN.md:14`, `docs/spec/BLACKVAULT-SPEC.md:381` | Textos de planificación que aún dicen «Fase 1 en curso». Son documentos de Fase 1 con fecha de emisión; se registran para evitar que se citen como estado vigente. |

No se encontraron inconsistencias en las cifras de pruebas (§4), en los dictámenes de QA/Seguridad/Code Reviewer (§5), en la barrera de streaming ni en la gobernanza de publicación/secretos (§6).

## 8. Veredicto de cierre de Fase 5

**VEREDICTO: CIERRE DE FASE 5 CONDICIONADO — `terminado_no_verificado` para cierre formal.**

- **Verificado sin reservas:** ejecución real (53 passed, 2 skipped, rc=0), 47 módulos, CLI `00`-`09`, 9/9 entregables del CO, 3/7 documentos de Fase 5, aprobaciones independientes vigentes (QA, Seguridad, Code Reviewer ciclo 1, verificación de ciclo 2), ausencia de repositorio Git y ausencia de secretos.
- **No verificado para cierre pleno:** 4 documentos de Fase 5 con texto contradictorio (I-1, I-2, I-3, I-4, más I-5 e I-6 en manuales), y 2 documentos de control de estado desactualizados (I-7, I-8). En particular, **CA-10 no puede declararse cerrado sin reservas**: el README es correcto, pero `INSTALL.md:46` contradice la instalación reproducible y no se ha ejecutado una verificación independiente en entorno limpio siguiendo **solo** el README.
- **Bloqueos abiertos:** ninguno técnico ni de seguridad en el modo de operación única. Las limitaciones de streaming, multiplataforma, Argon2id, ACL de Windows y Docker son **declaradas y gobernadas**, no defectos nuevos.

## 9. Recomendación ejecutiva al CO

1. **No autorizar aún la frase «Fase 5 terminada y verificada» en el acta de cierre del PM.** Autorizar en su lugar una corrección documental de una sola pasada (Nivel 1/2, no requiere decisión del CO): I-1 a I-6 en `INSTALL.md:46`, `CHANGELOG.md:27,35,42-44`, `USER-MANUAL.md:51,95`, `ARCHITECTURE.md:39`, `SECURITY-LIMITATIONS.md:41-61,72`; y actualizar `PROJECT_STATUS.md` y `TASK_BOARD.md` (I-7, I-8). Sin tocar código, pruebas ni actas de revisión.
2. **Tras esa pasada, verificar de nuevo solo los textos corregidos** y cerrar F6-01. No hace falta repetir la batería si no cambia el código; la ejecución de este acta ya es la evidencia de referencia (53/2).
3. **Mantener sin cambios las decisiones ya tomadas**: no publicar, no hacer commit/push ni crear remoto sin autorización explícita del CO (Nivel 3). No hay repositorio Git y debe seguir sin haberlo hasta esa autorización.
4. **Cerrar CA-09 con los tres dictámenes existentes** (QA-REPORT, SEC-CODE-REVIEW/SEC-CYCLE2-VERIFY, CODE-REVIEW/CODE-REVIEW-CYCLE1), citando cada revisor, fecha, alcance y veredicto; **CA-10 queda supeditado** a la corrección de I-1 y a una ejecución desde entorno limpio guiada solo por el README.
5. **Limitaciones que deben seguir explícitas en la entrega:** streaming bloqueado por Seguridad (F-01..F-12, C-01..C-08; 2 SKIP; límite de 64 MiB; CA-07 y prueba 9 no superados en modalidad por bloques); Argon2id no disponible en v1; primera entrega solo macOS (Linux/Windows BLOQUEADOS en QA-13b); ACL de solo propietario en Windows pendiente; puertos Docker `0.0.0.0` como riesgo de infraestructura del departamento, no del producto. Mejora menor no bloqueante: OBS-01 (`0` no es alias de `00`).

## 10. Declaración de integridad

Todas las cifras y citas de este acta proceden de comandos ejecutados o de archivos leídos en el directorio `/Users/ing_juan/Desktop/BlackVault`. No se ha inventado resultado de prueba, dictamen ni evidencia. No se han modificado código, pruebas ni actas existentes; el único archivo creado es el presente informe. Se ha declarado expresamente el efecto lateral de la ejecución de `pytest` exigida en §1.
