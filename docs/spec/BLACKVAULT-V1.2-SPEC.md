# BLACKVAULT — Especificación funcional y técnica del incremento v1.2 (archivos individuales con streaming y error de espacio claro)

**Documento:** `docs/spec/BLACKVAULT-V1.2-SPEC.md`
**Estado:** PROPUESTA DE FASE 1 — SOLO DOCUMENTOS. **NO autoriza implementación**, no modifica código, actas, `DECISIONS.md` ni el estado del producto; no declara tecnología verificada (toda biblioteca es **CANDIDATA A VERIFICAR EN FASE 2**) y no sustituye el dictamen de Seguridad ni la aprobación expresa del CO.
**Fecha:** 2026-11-27 (CST, UTC-06:00).
**Revisión:** v1.2-r2 — reelaboración documental tras `docs/reviews/V12-BA-REVIEW.md` (BA-V12-01..06) y `docs/reviews/V12-CTO-ARCHITECTURE.md` (CTO-V12-1 y adaptaciones de contrato). Se añade el «Anexo de resolución» al final. No se han modificado las revisiones, las actas ni `DECISIONS.md`.
**Predecesora:** `docs/spec/BLACKVAULT-V1.1-SPEC.md`. Esta especificación **conserva la numeración y los nombres de sus 22 secciones** (y, por traslación, los de v1.0) y añade únicamente el incremento v1.2.
**Solicitante:** CO, punto 14 de `DECISIONS.md` (`DECISIONS.md:46`). Decisiones D-1/D-2 ya cerradas por el CO en el punto 15 (`DECISIONS.md:47`).

---

## Control y régimen del documento

| Concepto | Valor |
|---|---|
| Incremento | v1.2 — `[01] Encrypt File` y `[02] Decrypt File` sobre el pipeline de streaming v2; error de espacio explícito y distinto del de formato. |
| Modalidad de trabajo | **Solo documentación.** No se ha programado, instalado ni modificado código, actas ni decisiones en este incremento. |
| Objetivo concreto | Que los archivos individuales de cualquier tipo y tamaño puedan cifrarse/descifrarse sin el límite operativo de 64 MiB **y sin el techo de 2 GiB del pipeline** — una vez exista espacio físico suficiente y se dicte la cota (§10.5). `Photos-1-005` es una **carpeta** y se procesa por `[10]`/`[11]` (§19.3). |
| Hecho disparador | Intento real de cifrar `Photos-1-005` rechazado con «Formato o cota no soportada; no se realizó ninguna operación» (`DECISIONS.md:46`). **Causa inmediata: espacio insuficiente; causa adicional detectada: techo de 2 GiB (CTO-V12-1).** |
| Formato | Se **reutiliza sin cambios** el formato v2 aprobado (`version = 0x0002`, `kind = 0x01` para archivo individual). No se propone modificar ninguna fijación SF-1..SF-5 de la spec v1.1 §15.4. |
| Decisión de extensión | **DECISIÓN DEL CO REGISTRADA** (`DECISIONS.md:47`, punto 15; D-1): archivos individuales v2 → `.bvault`; `.enc` queda reservado a v1 en solo lectura. No se re-pregunta al CO. Véase §10.4. |
| Guarda de espacio | **DECISIÓN DEL CO REGISTRADA** (`DECISIONS.md:47`, punto 15; D-2): por defecto ≈2× el volumen + 64 MiB, con variable de entorno opcional `BLACKVAULT_SPACE_FACTOR` para reducir el factor hasta un mínimo de 1.0. **Único residual: NS-2, a dictamen de Seguridad.** Véase §8 RF-V12-13 y §15.4. |
| Cota de tamaño | **HALLAZGO BLOQUEANTE CTO-V12-1 — NO APROBADO.** `settings.STREAM_MAX_FILE_SIZE = 2 GiB` (`settings.py:38-40`), aplicado en `streaming.py:98` y `format.py:200`, hace que un archivo de 5.1 GiB **siga fallando** con `UnsupportedFormatError`. Se propone ampliar a 8 GiB o eliminar la cota sujeta a espacio, con **dictamen de Seguridad pendiente (D-9, §10.5)**. |
| Bloqueo | La spec **no autoriza implementación**. Requiere dictamen de Seguridad sobre la extensión a `[01]`/`[02]`, la nueva clase de error, NS-2, la congelación NS-3/NS-4 y la cota de tamaño; y autorización operativa previa. |
| Publicación | La publicación en GitHub sigue exigiendo autorización expresa adicional del CO (v1.1-7, `DECISIONS.md:42`). |

## Fuentes consultadas (leídas, sin modificarlas)

1. `docs/spec/BLACKVAULT-V1.1-SPEC.md` — 22 secciones, formato v2 congelado, fijaciones SF-1..SF-5, clasificación de mensajes §14.1 (con cuarta columna «Criterios / pruebas») y criterios CA-V11-01..15.
2. `docs/reviews/V11-SEC-FINAL-CLOSURE.md` — cierre de condiciones; activación de streaming autorizada para `[10]`/`[11]`; coyuntura F-07 (§3, archivo vacío N=1, evidencia C7-EMPTY).
3. `docs/spec/BLACKVAULT-SPEC.md` — spec v1.0, convenciones de etiquetado y 22 secciones originales.
4. `DECISIONS.md` — punto 14 (`DECISIONS.md:46`), punto 15 (`DECISIONS.md:47`; D-1 y D-2 cerradas), v1.1-8 (`DECISIONS.md:43`), streaming autorizado (`DECISIONS.md:44`).
5. `docs/reviews/V12-BA-REVIEW.md` — BA-V12-01..06, veredicto REQUIERE AJUSTES.
6. `docs/reviews/V12-CTO-ARCHITECTURE.md` — CTO-V12-1 (bloqueante) y adaptaciones CTO-V12-2..5.
7. `src/blackvault/services/{encryption_service,decryption_service,folder_service,verification_service,info_service}.py`, `src/blackvault/core/streaming.py`, `src/blackvault/integrity/{format,verifier}.py`, `src/blackvault/files/{paths,safe_write,io_stream}.py`, `src/blackvault/config/settings.py`, `src/blackvault/errors/exceptions.py` — estado real del código, leído en modo solo lectura.
8. Comandos de solo lectura ejecutados para esta spec: `df -h <HOME>/Downloads`, `find … -type f | wc -l`, `du -sh`, `find … -type l | wc -l` (resultados en «Estado real verificado»).

## Estado real verificado en disco

- [REQUISITO CONFIRMADO — HALLAZGO VERIFICADO] `find <HOME>/Downloads/Photos/Photos-1-005 -type f | wc -l` → `1326`; `du -sh …` → `5.1G`; `find … -type l | wc -l` → `0`. Todos los elementos son archivos regulares; **no hay filtro por tipo ni enlaces simbólicos**. Es una **carpeta**, no un archivo individual.
- [REQUISITO CONFIRMADO — HALLAZGO VERIFICADO] `df -h <HOME>/Downloads` → `/dev/disk1s1 177Gi 157Gi 1.8Gi 99% /System/Volumes/Data` al redactar la spec original. En el momento del intento fallido había ≈2.5 GiB libres (`DECISIONS.md:46`). **Hoy hay menos espacio que entonces.**
- [REQUISITO CONFIRMADO — HALLAZGO VERIFICADO] Causa inmediata del rechazo: `folder_service.py:55-66` (`_check_free_space`) exige `free >= 2 * estimated + 64 * 1024 * 1024` y lanza `UnsupportedFormatError` (`exceptions.py:92-95`: «Formato o cota no soportada; no se realizó ninguna operación.») tanto por insuficiencia (`:65-66`) como por `OSError` al consultar `disk_usage` (`:63-64`). **El mensaje es engañoso: no hubo problema de formato.**
- [REQUISITO CONFIRMADO — HALLAZGO VERIFICADO] `[01]` `encryption_service.py:16-27` usa `read_bounded(...)` + `atomic_write_bytes(...)` de operación única; `[02]` `decryption_service.py:16-30` usa `read_bounded(limit=MAX_FILE_SIZE + 1024)` + `split_file`. **Materializan el payload en memoria y están sujetos al umbral de 64 MiB** (`settings.py:17`). El pipeline de streaming (`folder_service.py:146-151,177-179`) solo está disponible en `[10]`/`[11]`.
- [HALLAZGO CTO-V12-1 — BLOQUEANTE — VERIFICADO] **El pipeline v2 no elimina el techo de tamaño: lo traslada de 64 MiB a 2 GiB.** `_encrypt_into` exige `total <= settings.STREAM_MAX_FILE_SIZE` (`streaming.py:98`) y `_materialize_chunks` aplica la misma cota (`:75`); en lectura, `validate_header_v2` rechaza `plaintext_len > STREAM_MAX_FILE_SIZE` (`format.py:200`). `settings.py:38-40` fija el valor por defecto en `2 * 1024 ** 3` (2 GiB), configurable por `BLACKVAULT_STREAM_MAX_FILE_SIZE`. **Reutilizar el pipeline tal cual hace que un archivo de 5.1 GiB falle con `UnsupportedFormatError` incluso con disco suficiente.** Los CAs originales (200 MiB y 1.3 GiB) están por debajo de 2 GiB: una batería así pasaría y el objetivo real seguiría fallando. Véase §10.5, CA-V12-16 y P-V12-15.
- [REQUISITO CONFIRMADO — HALLAZGO VERIFICADO] `[06]` `verification_service.py:17-25` enruta v2 a un analizador separado, pero lee `2 * STREAM_MAX_FILE_SIZE` (4 GiB) y `verifier.verify_v2(data)` materializa el contenedor en RAM (`streaming.py:288-301`). Para 5.1 GiB esta vía no sirve (residual R-1).
- [REQUISITO CONFIRMADO — HALLAZGO VERIFICADO] `[07]` `info_service.py:15-40` llama a `verifier.structural_check_v2(raw)`: **comprueba solo estructura, no autenticidad**, y `file_info` no recibe clave (CTO-V12-3).
- [REQUISITO CONFIRMADO — HALLAZGO VERIFICADO] `output_path_for_encrypt` siempre añade `.enc` (`paths.py:29-31`) y `output_path_for_decrypt` solo recorta `.enc` (`:34-37`); las de carpeta usan `.bvault` y `_restored` (`:71-78`). El cambio de extensión y la distinción de sufijos exigen tocar `files/paths.py` (CTO-V12-5).
- [REQUISITO CONFIRMADO] `InsufficientSpaceError` **no existe** en `errors/exceptions.py` (`:8-129`). `AtomicWriter` crea el temporal en `__enter__` (`safe_write.py:25-31`): toda guarda de espacio debe ejecutarse antes de entrar en ese context manager.
- [REQUISITO CONFIRMADO] Esta especificación modifica únicamente `docs/spec/BLACKVAULT-V1.2-SPEC.md`.

## Regla de bloqueo (no negociable)

[REQUISITO CONFIRMADO] Esta spec **no autoriza implementación**, no conmuta barreras, no activa nuevas excepciones en código y no ejecuta la prueba real sobre `Photos-1-005`. El pipeline v2 ya fue aprobado por Seguridad para `[10]`/`[11]` (`V11-SEC-FINAL-CLOSURE.md` §1.2), pero **su extensión a `[01]`/`[02]`**, la creación de `InsufficientSpaceError`, la sustitución de la comprobación de `[07]`, **la cota de tamaño (CTO-V12-1/D-9)** y el factor de espacio (residual NS-2 de la decisión D-2) requieren **dictamen de Seguridad** y la autorización operativa correspondiente antes de escribir código. D-1 y D-2 están cerradas por el CO (`DECISIONS.md:47`) y no se reescalan. Ninguna sección de este documento se interpreta como permiso para programar, instalar dependencias ni ejecutar pruebas del producto. **Toda biblioteca permanece CANDIDATA A VERIFICAR EN FASE 2.**

## Qué es nuevo en v1.2 frente a v1.1

| # | Novedad | Estado en v1.1 | Estado en esta v1.2 |
|---|---|---|---|
| 1 | Streaming en `[01]`/`[02]` | Solo `[10]`/`[11]` usaban el pipeline v2; `[01]`/`[02]` operación única ≤64 MiB | **REQUISITO CONFIRMADO:** mismo pipeline v2, sin límite de 64 MiB, sin acumular payload en memoria; **supeditado a la cota de CTO-V12-1** |
| 2 | Todo tipo de archivo | Límite operativo por tamaño; sin filtro por tipo | **REQUISITO CONFIRMADO:** binarios, ISO, ZIP, HEIC, MP4, videos grandes; **no se introduce sniffing ni filtro por extensión**; fixtures definidas en §19.1 |
| 3 | `InsufficientSpaceError` | Espacio insuficiente → `UnsupportedFormatError` (mensaje engañoso) | **REQUISITO CONFIRMADO (diseño):** clase nueva, mensaje con requerido/disponible/acción; texto exacto a NS-1 |
| 4 | Guarda de espacio | ≈2× + 64 MiB (v1.1-8) | **DECISIÓN DEL CO REGISTRADA** (`DECISIONS.md:47`, D-2): se mantiene por defecto; variable `BLACKVAULT_SPACE_FACTOR`, mínimo 1.0; único residual NS-2 (Seguridad) |
| 5 | Verdad física del disco | No se declaraba explícitamente | **REQUISITO CONFIRMADO:** con 2.5 GiB (hoy 1.8 GiB) no es posible cifrar 5.1 GiB; la herramienta no puede eludir el disco |
| 6 | Extensión de archivo individual v2 | `.enc` v1 / `.bvault` carpetas | **DECISIÓN DEL CO REGISTRADA** (`DECISIONS.md:47`, D-1): v2 individual → `.bvault`, con `kind = 0x01` |
| 7 | `[06]`/`[07]` sobre v2 individual | `[06]` materializa en RAM; `[07]` solo estructura | **REQUISITO CONFIRMADO (diseño):** `authenticate_stream_file`, sin segunda autenticidad; `[07]` con clave o «sin verificar» (D-3) |
| 8 | Prueba real `Photos-1-005` | No aplicaba | **PENDIENTE — solo después de que el usuario libere espacio**; se procesa con `[10]`/`[11]`, no con `[01]`/`[02]` |
| 9 | Cota de 2 GiB del pipeline | `STREAM_MAX_FILE_SIZE = 2 GiB` heredado, no citado en la spec | **HALLAZGO CTO-V12-1 BLOQUEANTE, NO APROBADO:** proponer 8 GiB o eliminación sujeta a espacio; CA-V12-16 y P-V12-15 PENDIENTES (§10.5) |

## Convenciones de etiquetado

- **[REQUISITO CONFIRMADO]** — Procede del CO (`DECISIONS.md:46-47`), del código verificado o de la spec v1.1/v1.0. No es negociable en esta fase.
- **[DECISIÓN DEL CO REGISTRADA]** — Decisión ya cerrada por el CO en `DECISIONS.md:47` (punto 15, D-1 y D-2). **No se presenta como propuesta ni se reescala**; solo pueden quedar residuales técnicos explícitos (NS-2).
- **[SUPUESTO]** — Se asume para dar coherencia a la spec; no confirmado por el CO; debe registrarse en `DECISIONS.md`.
- **[RECOMENDACIÓN]** — Juicio técnico del Spec Writer; requiere validación.
- **[PROPUESTA SUJETA A VALIDACIÓN]** — Juicio técnico que exige dictamen del CTO, del PM, de Seguridad o del CO. **No se presenta como aprobado.**
- **[PROPUESTA SUJETA A DICTAMEN DE SEGURIDAD]** — Debe ser resuelta por Seguridad antes de cualquier implementación; afecta a la clasificación de errores, al margen de espacio o a la cota de tamaño.
- **[CANDIDATA A VERIFICAR EN FASE 2]** — Tecnología no declarada verificada en este incremento; requiere venv, versión fijada, instalación, prueba mínima ejecutada y registro reales.
- **[PENDIENTE]** — Actividad no ejecutada y condicionada a un hecho externo (p. ej., liberar espacio en disco o dictamen de Seguridad).

---

## 1. Nombre del proyecto

- [REQUISITO CONFIRMADO] **BLACKVAULT** — herramienta profesional de ciberseguridad, CLI exclusiva, sin GUI, navegador ni aplicación web.
- [REQUISITO CONFIRMADO] Nombre del incremento: **BLACKVAULT v1.2 — archivos individuales con streaming y error de espacio claro**.
- [REQUISITO CONFIRMADO] Multiplataforma macOS / Linux / Windows mientras las dependencias lo permitan; primera entrega macOS con núcleo portable (`DECISIONS.md:23`).
- [DECISIÓN DEL CO REGISTRADA — `DECISIONS.md:47`, punto 15, D-1] Extensión de los archivos individuales v2: **`.bvault`** (misma familia de contenedores streaming que `[10]`/`[11]`), con `kind = 0x01`. No sujeta a nueva validación. Véase §10.4.

## 2. Resumen ejecutivo

[REQUISITO CONFIRMADO] El CO solicitó (`DECISIONS.md:46`) que `[01] Encrypt File` y `[02] Decrypt File` acepten archivos de **cualquier tamaño y tipo** mediante el **mismo pipeline de streaming v2 ya aprobado** en v1.1 (nonce global 32+64, presupuesto 2^32, commit HKDF, AAD desde bytes leídos, cabecera de 78 bytes, `kind = 0x01` para archivo), sin acumular el payload en memoria, con escritura incremental a temporal y promoción atómica solo tras verificar todas las etiquetas y el commit. Debe conservarse la lectura de `.enc` v1 sin degradación.

[REQUISITO CONFIRMADO] El rechazo real de `Photos-1-005` —una **carpeta** de 1326 archivos— no fue un filtro de tipo: fue la guarda de espacio (`folder_service.py:55-66`) devolviendo `UnsupportedFormatError`. Se introduce **`InsufficientSpaceError`**, con mensaje que indica requerido, disponible y acción sugerida, separada de `UnsupportedFormatError` y de `AuthenticationError`. La guarda por defecto se mantiene en ≈2× + 64 MiB por decisión del CO ya registrada (`DECISIONS.md:47`, D-2); el factor `BLACKVAULT_SPACE_FACTOR` está decidido en producto, con único residual NS-2 a dictamen de Seguridad.

[HALLAZGO CTO-V12-1 — BLOQUEANTE] El pipeline v2 heredado tiene un techo de **2 GiB** (`settings.py:38-40`; `streaming.py:98`; `format.py:200`). Sin resolverlo, un archivo de 5.1 GiB seguiría siendo rechazado con `UnsupportedFormatError` **aun con disco suficiente**, que es exactamente el error engañoso que el incremento quiere suprimir. Esta spec reconoce la cota, propone ampliarla a 8 GiB o eliminarla sujeto a espacio, y somete la decisión a Seguridad (D-9, §10.5). **No la presenta como aprobada.**

[REQUISITO CONFIRMADO] **No se inventa capacidad:** con 2.5 GiB libres (1.8 GiB hoy) no es posible cifrar 5.1 GiB. Incluso con el factor mínimo 1.0 harían falta ≈5.2 GiB. La herramienta debe decirlo claramente; no puede eludir la física del disco. `[06]`/`[07]` deben reconocer archivos individuales v2 y verificar autenticidad completa, no solo estructura.

[PROPUESTA SUJETA A VALIDACIÓN] Todo lo anterior es diseño. Esta spec **no autoriza implementación**; requiere dictamen de Seguridad, decisiones pendientes (D-3..D-10) y liberación de espacio real antes de la prueba sobre la carpeta `Photos-1-005`. Los beneficios de `[01]`/`[02]` se demuestran con los fixtures individuales de §19.2, no con esa carpeta.

## 3. Problema que resuelve

- [REQUISITO CONFIRMADO — HALLAZGO VERIFICADO] **Límite operativo de 64 MiB en `[01]`/`[02]`.** `encryption_service.py:16-27` y `decryption_service.py:16-30` leen el archivo completo con `read_bounded` y construyen un blob en memoria (`build_header`, `atomic_write_bytes`). `settings.py:17` fija `MAX_FILE_SIZE = 64 MiB`. Un ISO, ZIP, MP4 o HEIC de varios GiB no puede procesarse.
- [HALLAZGO CTO-V12-1 — VERIFICADO — BLOQUEANTE] **Techo de 2 GiB en la vía streaming.** `streaming.py:98`, `streaming.py:75` y `format.py:200` aplican `STREAM_MAX_FILE_SIZE` (2 GiB por defecto, `settings.py:38-40`). El pipeline «tal cual» rechaza >2 GiB con `UnsupportedFormatError`; el caso real de 5.1 GiB queda fuera y los CAs de 200 MiB/1.3 GiB no lo detectan. Véase §10.5.
- [REQUISITO CONFIRMADO — HALLAZGO VERIFICADO] **Error de espacio mal clasificado.** `folder_service.py:63-66` lanza `UnsupportedFormatError` por insuficiencia y por fallo al consultar `disk_usage`. El usuario vio «Formato o cota no soportada; no se realizó ninguna operación» aunque el contenido era válido. El error de espacio debe tener clase y mensaje propios.
- [REQUISITO CONFIRMADO — HALLAZGO VERIFICADO] **`[06]` no escala.** `verification_service.py:19-22` limita la lectura a `2 * STREAM_MAX_FILE_SIZE` (4 GiB) y materializa en RAM; un contenedor de 5.1 GiB no es verificable con esa frontera.
- [REQUISITO CONFIRMADO — HALLAZGO VERIFICADO] **`[07]` solo mira estructura.** `info_service.py:20` usa `structural_check_v2` y no recibe clave: muestra metadatos de un archivo manipulado como si fueran información fiable.
- [REQUISITO CONFIRMADO] **No hay filtro por tipo de archivo en ninguna capa.** El problema es de tamaño, memoria, cota y espacio; esta spec corrige esas causas, no introduce restricciones de formato de contenido.

## 4. Objetivo general

[REQUISITO CONFIRMADO] Habilitar en `[01]`/`[02]` el cifrado y descifrado de archivos individuales de cualquier tipo y tamaño, reutilizando sin modificación el pipeline de streaming v2 aprobado, y sustituir el error genérico de formato/cota por un error de espacio explícito, operativo y distinto, sin inventar capacidad donde el disco no la tiene. El objetivo queda condicionado a resolver la cota de 2 GiB (CTO-V12-1/D-9, §10.5) y a los dictámenes de Seguridad; la carpeta real `Photos-1-005` se cubre por `[10]`/`[11]` (§19.3).

## 5. Objetivos específicos

1. [REQUISITO CONFIRMADO] Eliminar el límite práctico de 64 MiB en `[01]`/`[02]` usando el pipeline v2 con `kind = 0x01`.
2. [REQUISITO CONFIRMADO] Procesar cualquier contenido binario (ISO, ZIP, HEIC, MP4, videos grandes) sin sniffing ni filtro por extensión.
3. [REQUISITO CONFIRMADO] Mantener el consumo de memoria plano: sin acumular el payload en memoria; escritura incremental a temporal y promoción atómica solo tras verificar tags y commit; medición reproducible según §19.1.
4. [REQUISITO CONFIRMADO] Conservar la lectura de `.enc` v1 sin degradación ni conversión automática.
5. [REQUISITO CONFIRMADO] Crear `InsufficientSpaceError` con requerido, disponible y acción sugerida; separarla de `UnsupportedFormatError` y de `AuthenticationError`.
6. [DECISIÓN DEL CO REGISTRADA — `DECISIONS.md:47`, D-2] Mantener la guarda por defecto ≈2× + 64 MiB y la variable opcional `BLACKVAULT_SPACE_FACTOR` con mínimo 1.0; advertir que reducir el margen aumenta el riesgo de fallo a mitad de operación. Residual: NS-2 (Seguridad).
7. [REQUISITO CONFIRMADO] Hacer que `[06]`/`[07]` reconozcan archivos individuales v2 y verifiquen autenticidad completa (todas las etiquetas y el commit), no solo estructura; `[06]` reutiliza `authenticate_stream_file` sin segunda implementación.
8. [REQUISITO CONFIRMADO] Declarar explícitamente que con 2.5 GiB libres (1.8 GiB hoy) no es posible cifrar 5.1 GiB y que la herramienta no elude la física del disco.
9. [DECISIÓN DEL CO REGISTRADA — `DECISIONS.md:47`, D-1] Aplicar la extensión `.bvault` a los archivos individuales v2, reservando `.enc` a v1. No se re-pregunta al CO.
10. [DECISIÓN DEL CO REGISTRADA — `DECISIONS.md:47`, D-2] Fijar el mecanismo de configuración del factor en Fase 3 (§20): variable de entorno `BLACKVAULT_SPACE_FACTOR`, default 2.0, mínimo 1.0, rechazo operativo de valores <1.0. Solo NS-2 queda a dictamen de Seguridad.
11. [PROPUESTA SUJETA A DICTAMEN DE SEGURIDAD — CTO-V12-1, D-9] Resolver la cota de 2 GiB del pipeline con una ampliación justificada (8 GiB) o su eliminación sujeta a espacio, y añadir un criterio y una prueba >2 GiB (§10.5, CA-V12-16, P-V12-15).

## 6. Alcance funcional

### 6.1 Incluido (REQUISITO CONFIRMADO salvo indicación)

- `[01] Encrypt File` y `[02] Decrypt File` sobre archivos individuales con el pipeline de streaming v2: nonce global 32+64, presupuesto 2^32, HKDF commit, AAD desde bytes leídos, cabecera de 78 bytes, `kind = 0x01`.
- Cualquier tipo de archivo: binarios, videos, ISO, ZIP, HEIC, MP4, incluidos archivos >64 MiB, >1 GiB y >5 GiB **siempre que haya espacio físico y se dicte la cota (§10.5)**.
- Escritura incremental a archivo temporal en el mismo directorio que el destino; promoción atómica solo tras verificar todos los tags y el commit.
- `InsufficientSpaceError` con mensaje operativo; conservación de `UnsupportedFormatError` para formato/cota y de `AuthenticationError` para autenticidad.
- Guarda de espacio por defecto ≈2× + 64 MiB y variable `BLACKVAULT_SPACE_FACTOR` (mínimo 1.0): **decisión del CO registrada**, con único residual NS-2 a dictamen de Seguridad.
- `[06]`/`[07]`: reconocimiento de v2 individual; `[06]` usa verificación streaming reutilizando `authenticate_stream_file`; `[07]` verifica con clave o marca «sin verificar» (D-3).
- Lectura de `.enc` v1 sin degradación; rutas de salida que distingan `.bvault` de `.enc` y sufijos distintos para `[02]` y `[11]` (CTO-V12-5, §10.2).
- Regresión de `[10]`/`[11]` (carpetas) y de las pruebas originales; `Photos-1-005` se procesa por esa vía (§19.3).
- Procedimiento reproducible de medición de RSS mediante entrypoint no interactivo y punto de inyección en la capa de servicios (§19.1).

### 6.2 Excluido

- [REQUISITO CONFIRMADO] Modificar cualquiera de las fijaciones SF-1..SF-5 de la spec v1.1 (nonce, presupuesto, fórmula del commit, `header_len = 78`, manifiesto en el flujo). Cambiarlas reabre el dictamen. La cota de tamaño **no es una fijación SF**; su tratamiento está en §10.5.
- [REQUISITO CONFIRMADO] Introducir algoritmos criptográficos propios, cambiar AES-256-GCM o alterar el formato v1.
- [REQUISITO CONFIRMADO] Filtros, detección por magic bytes, cuarentenas o rechazo por extensión/tipo de contenido: **no existe tal restricción**; las fixtures de §19.1 son archivos renombrados.
- [REQUISITO CONFIRMADO] Eludir la física del disco: comprimir, descartar datos, sobrescribir el origen ni «cifrar en huecos».
- [REQUISITO CONFIRMADO] Conservar metadatos del sistema de archivos (permisos, propietario, fechas), decisión v1.1-3.
- [REQUISITO CONFIRMADO] Habilitar Argon2id, GUI, nube, control de acceso por usuarios ni recuperación sin clave.
- [REQUISITO CONFIRMADO] Publicar en GitHub ni ejecutar la prueba real sobre `Photos-1-005` en esta fase.
- [SUPUESTO] No se conserva el número de chunks entre ejecuciones más allá de lo que exige el formato v2; la reserva atómica del contador sigue siendo la fuente de verdad.

## 7. Funcionalidades principales

### 7.1 `[01] Encrypt File` en streaming

[REQUISITO CONFIRMADO] El servicio deja de usar `read_bounded` + `atomic_write_bytes` de operación única y entrega al pipeline v2 un iterador de chunks alineados de `chunk_size` (1 MiB por defecto, máximo 64 MiB), con `total` = tamaño del archivo y `count = ceil(total / chunk_size)` mínimo 1. Cabecera v2 de 78 bytes con `kind = 0x01`, `flags = 0x00`, `metadata_len = 0`. Salida a temporal y promoción atómica solo tras verificar commit. El caso vacío produce `count = 1` y un chunk vacío verificado (regresión de F-07, ya cerrada en v1.1; `V11-SEC-FINAL-CLOSURE.md:112`). La guarda de espacio se invoca antes de crear el temporal y la cota de tamaño se rige por §10.5. No se introduce sniffing.

### 7.2 `[02] Decrypt File` en streaming

[REQUISITO CONFIRMADO] El servicio deja de usar `read_bounded(limit=MAX_FILE_SIZE + 1024)` + `split_file`. Usa `peek_version` (`format.py:233-242`) para enrutar: v2 (`kind = 0x01`) → `decrypt_stream_to_file` sobre el contenedor, escribiendo cada chunk verificado a un temporal en el directorio del destino y promoviendo solo tras verificar todas las etiquetas y el `commit_tag`; v1 (`0x0001`, `.enc`) → ruta separada sin degradación. `estimated = header.plaintext_len` se lee de la cabecera para la guarda, antes del temporal. La cota de lectura se rige por §10.5.

### 7.3 `[06]` y `[07]` sobre archivos individuales v2

- [REQUISITO CONFIRMADO — adaptación CTO-V12-2] `[06] Verify Encrypted File`: reconoce `version = 0x0002`, `kind = 0x01` y ejecuta **verificación de autenticidad completa** (todas las etiquetas de chunk y `commit_tag`) con la clave proporcionada; `valid = True` solo tras esa verificación. Debe invocar `authenticate_stream_file(key, key_id, path)` (`core/streaming.py`, envoltorio delgado sobre `_authenticate_stream`, con `sink=None`) y `verifier.verify_v2_stream(path, key, key_id)`; **no se reimplementa la autenticidad ni se invoca una segunda implementación** (RNF-V12-08). Sin materialización del contenedor en RAM, sin barrera `require_approval()` (residual R-3) y sin entregar contenido. Esto cierra el residual R-1 para el caso de archivo individual, sujeto a NS-4.
- [REQUISITO CONFIRMADO — adaptación CTO-V12-3] `[07] File Information`: reconoce el mismo contenedor. Hoy `InfoService.file_info(source)` no recibe clave (`info_service.py:15`), por lo que la opción de verificación completa exige propagar `KeyMaterial` desde el adaptador CLI hasta el servicio e invocar `verify_v2_stream` antes de presentar campos como fiables; la alternativa es presentarlos marcados explícitamente como «sin verificar» y ofrecer la verificación completa. **La elección es D-3 (CTO/BA/Seguridad), pendiente.** En ambos casos, cero contenido a la CLI y cero nonces/etiquetas/claves en logs.
- [REQUISITO CONFIRMADO] Ninguna de las dos operaciones entrega contenido ni filtra nonces, etiquetas ni claves.

### 7.4 Error de espacio claro

[REQUISITO CONFIRMADO] `InsufficientSpaceError` sustituye a `UnsupportedFormatError` en la guarda de espacio compartida, tanto en la rama de insuficiencia como en la de `OSError` al consultar `disk_usage`. Mensaje operativo con: (a) bytes requeridos, (b) bytes libres disponibles y volumen comprobado, (c) acción sugerida (liberar espacio o elegir otro destino), (d) «No se realizó ninguna operación». Distinto del mensaje de formato/cota —que sigue cubriendo la cota de CTO-V12-1 mientras no se resuelva— y del mensaje uniforme de autenticidad. Texto exacto a dictamen de Seguridad (NS-1).

### 7.5 Operaciones de menú afectadas

| Opción | Cambio |
|---|---|
| `[01] Encrypt File` | Streaming v2; sin límite de 64 MiB; salida `.bvault` (D-1, decisión del CO registrada); cota según §10.5; sin sniffing. |
| `[02] Decrypt File` | Streaming v2; acepta `.bvault` v2 y `.enc` v1; sufijo de salida propio, distinto de `[11]` (CTO-V12-5). |
| `[06] Verify Encrypted File` | Verificación completa y streaming de v2 individual vía `authenticate_stream_file`, sin segunda autenticidad. |
| `[07] File Information` | Reconocimiento de v2 individual; con clave verifica, o marca «sin verificar» según D-3. |
| `[10]/[11]` | Sin cambios funcionales; misma guarda compartida; regresión obligatoria, incluida `Photos-1-005`. |

## 8. Requisitos funcionales

- **RF-V12-01** [REQUISITO CONFIRMADO] `[01]` y `[02]` aceptan archivos de cualquier tipo y tamaño; se elimina el rechazo por `MAX_FILE_SIZE = 64 MiB` para la vía streaming. No se introduce filtro por extensión ni por contenido. Queda supeditado a la cota de §10.5.
- **RF-V12-02** [REQUISITO CONFIRMADO] El cifrado usa el **mismo pipeline v2 aprobado**: `version = 0x0002`, `kind = 0x01`, `flags = 0x00`, nonce = `R` aleatorio de 32 bits + contador global monótono por clave de 64 bits (12 bytes), cabecera de 78 bytes derivada de la serialización canónica, `metadata_len = 0`.
- **RF-V12-03** [REQUISITO CONFIRMADO] AAD por chunk desde bytes leídos: `AAD_i = "BVCHNK01" || H_stream || uint64_be(i) || uint32_be(clen_i)`. Registro de cierre `M_commit = "BVCMIT01" || H_stream || uint64_be(chunk_count) || tag_N-1`, con `K_commit = HKDF-Expand(PRK, "BLACKVAULT/COMMIT/v1" || key_id || H_stream, 32)`, PRK = clave maestra. Presupuesto de 2^32 invocaciones GCM por clave con reserva atómica crash-safe. **Ninguno de estos valores se modifica.**
- **RF-V12-04** [REQUISITO CONFIRMADO] El payload **nunca se acumula en memoria**: el cifrado entrega un iterador de chunks alineados y el descifrado escribe cada chunk verificado a un temporal. Pico de RSS plano respecto del tamaño del archivo, medible según §19.1.
- **RF-V12-05** [REQUISITO CONFIRMADO] La promoción atómica del resultado ocurre **solo después** de verificar todas las etiquetas de chunk y el `commit_tag`. Cualquier fallo deja sin salida definitiva ni temporales huérfanos.
- **RF-V12-06** [REQUISITO CONFIRMADO] Los archivos `.enc` v1 (`0x0001`) se leen con el analizador separado, sin degradación ni auto-conversión; el archivo v1 permanece byte a byte intacto.
- **RF-V12-07** [DECISIÓN DEL CO REGISTRADA — `DECISIONS.md:47`, D-1] Los archivos individuales v2 usan extensión `.bvault`, con `kind = 0x01` distinguiéndolos de los contenedores de carpeta (`kind = 0x02`). `.enc` queda reservado a v1. Justificación en §10.4. No se re-pregunta al CO; la congelación formal del formato (NS-3) sigue en Seguridad.
- **RF-V12-08** [REQUISITO CONFIRMADO] `[06]` reconoce archivos individuales v2 y verifica autenticidad completa, no solo estructura; invoca `authenticate_stream_file` sin segunda implementación y sin materializar el contenedor en RAM.
- **RF-V12-09** [REQUISITO CONFIRMADO] `[07]` reconoce archivos individuales v2 y no presenta campos de un archivo no autenticado como fiables; verifica autenticidad completa con clave o marca explícitamente la información como «sin verificar» (D-3, pendiente).
- **RF-V12-10** [REQUISITO CONFIRMADO] Nueva excepción `InsufficientSpaceError` (subclase directa de `BlackVaultError`, hermana de `UnsupportedFormatError`) con mensaje que indica requerido, disponible, volumen comprobado y acción sugerida. Se lanza **antes** de crear cualquier temporal, también en la rama `OSError`.
- **RF-V12-11** [REQUISITO CONFIRMADO] `InsufficientSpaceError` es distinta de `UnsupportedFormatError` (formato/cota) y de `AuthenticationError` (clave/manipulación). Ninguna de las tres revela secretos ni causa criptográfica explotable; se mantiene la uniformidad C-08.
- **RF-V12-12** [REQUISITO CONFIRMADO] La guarda por defecto se mantiene: `free >= 2 * estimated + 64 * 1024 * 1024` (decisión v1.1-8 y D-2, `DECISIONS.md:43,47`). Si no puede determinarse el espacio libre, la operación falla cerrada con `InsufficientSpaceError`.
- **RF-V12-13** [DECISIÓN DEL CO REGISTRADA — `DECISIONS.md:47`, D-2] Opción de factor configurable por entorno mediante **`BLACKVAULT_SPACE_FACTOR`**, **mínimo 1.0**, valor por defecto 2.0, siempre con el margen de 64 MiB. Valores <1.0 se rechazan con mensaje operativo. El nombre y el mecanismo se congelan en Fase 3 (§20) sin reabrir la decisión del CO. Único residual: **NS-2, a dictamen de Seguridad**. Debe documentarse que reduce el margen y que, aun con 1.0, harían falta ≈5.2 GiB para 5.1 GiB.
- **RF-V12-14** [REQUISITO CONFIRMADO] La herramienta no afirma ni simula capacidad que no existe: si el disco no puede alojar el resultado, informa y se detiene; nunca elude la física del disco.
- **RF-V12-15** [REQUISITO CONFIRMADO] Ningún registro incluye claves, contraseñas, nonces ni etiquetas, en hex ni en Base64.
- **RF-V12-16** [REQUISITO CONFIRMADO] Se mantiene la política de instantánea y rechazo de tipos no regulares de v1.1 para `[10]`/`[11]`; en `[01]`/`[02]` un archivo regular se procesa tal cual, sin rechazo por su contenido.
- **RF-V12-17** [PROPUESTA SUJETA A DICTAMEN DE SEGURIDAD — CTO-V12-1, D-9] La cota `STREAM_MAX_FILE_SIZE` debe permitir el caso real de 5.1 GiB: se propone elevar su default a 8 GiB (configurable por `BLACKVAULT_STREAM_MAX_FILE_SIZE`) o eliminarla y gobernar solo por espacio físico y `MAX_CHUNK_COUNT`. **No aprobada**; decisión de Seguridad (C-03/v1.1-8) y del PM (Nivel 2). Detalle y justificación en §10.5.
- **RF-V12-18** [REQUISITO CONFIRMADO — adaptación CTO-V12-4] La guarda de espacio se extrae de `folder_service.py:55-66` a un helper compartido `files/space.py::ensure_free_space(destination, estimated, factor)` con tres llamadores (`[01]`, `[02]`, `[10]`/`[11]`), antes de `AtomicWriter.__enter__` (`safe_write.py:25-31`) y del `mkstemp` de `decrypt_folder` (`folder_service.py:169-173`). No se crea una segunda implementación.
- **RF-V12-19** [REQUISITO CONFIRMADO — adaptación CTO-V12-5] `files/paths.py` debe distinguir `.bvault` de `.enc` y producir un sufijo de destino para `[02]` distinto y determinista frente al `_restored` de `[11]`, para que un archivo `x.bvault` y una carpeta `x.bvault` no colisionen. El sufijo concreto se registra antes de Fase 3 (D-10, Nivel 2 PM/CTO).

## 9. Requisitos no funcionales

- **RNF-V12-01** [REQUISITO CONFIRMADO] Memoria: `RSS_pico ≤ 4 × chunk_size + 64 MiB` para cifrado, descifrado y verificación de archivos de 200 MiB y >1 GiB. Umbral heredado de CA-V11-07; medición reproducible con `/usr/bin/time -l` (macOS) o `-v` (Linux) sobre el entrypoint no interactivo de §19.1, **no sobre el arranque del menú interactivo**.
- **RNF-V12-02** [REQUISITO CONFIRMADO] Atomicidad: mismo directorio para temporal y destino; `fsync` + `os.replace` + limpieza del temporal en fallo. Sin salida parcial.
- **RNF-V12-03** [REQUISITO CONFIRMADO] Espacio: comprobación temprana, antes de crear temporales; fallo cerrado con `InsufficientSpaceError` si `disk_usage` no puede determinarse.
- **RNF-V12-04** [REQUISITO CONFIRMADO] Compatibilidad: lectura de `.enc` v1 y convivencia con `.bvault` v2 de carpeta y de archivo sin ambigüedad (RF-V12-19).
- **RNF-V12-05** [REQUISITO CONFIRMADO] Rendimiento: se registra duración como dato informativo, no como criterio exigible.
- **RNF-V12-06** [REQUISITO CONFIRMADO] Observabilidad: progreso por chunks y mensajes de error de las clases claramente diferenciadas, incluida la cota mientras no se resuelva.
- **RNF-V12-07** [REQUISITO CONFIRMADO] Portabilidad: macOS primero; Linux/Windows en entrega posterior, con la limitación de permisos de Windows documentada.
- **RNF-V12-08** [REQUISITO CONFIRMADO — CTO-V12-2] La verificación streaming de `[06]` reutiliza `authenticate_stream_file` sobre `_authenticate_stream`; **no se introduce una segunda implementación de autenticidad** y no invoca la barrera `require_approval()`.
- **RNF-V12-09** [PROPUESTA SUJETA A DICTAMEN DE SEGURIDAD — CTO-V12-1] Límite operativo de tamaño superior a 2 GiB, justificado y medible (CA-V12-16); la decisión de la cota no se da por aprobada.
- **RNF-V12-10** [REQUISITO CONFIRMADO — BA-V12-03] El hook determinista de medición se inyecta en la capa de servicios, nunca en `core/`; el entrypoint de medición es no interactivo y se invoca por comando real (§19.1).

## 10. Arquitectura técnica propuesta

### 10.1 Capas y contratos

- [REQUISITO CONFIRMADO] Se preserva la separación de capas: CLI → servicios → núcleo (`core/`), claves, archivos, integridad, configuración, errores y logging. **La CLI nunca importa criptografía ni `core/`**.
- [REQUISITO CONFIRMADO] `EncryptionService` y `DecryptionService` pasan a invocar `core.streaming.encrypt_stream_to_file` / `decrypt_stream_to_file`, el mismo contrato que ya usa `FolderService` (`folder_service.py:146-151,177-179`). No se crea una fachada criptográfica nueva. `encrypt_stream_to_file` ya consume un iterador de chunks y escribe vía `AtomicWriter`; `_authenticate_stream` ya es de un solo reader con `sink` opcional (`streaming.py:222-245`).
- [REQUISITO CONFIRMADO — CTO-V12-2] `VerificationService` e `InfoService` invocan `verifier.verify_v2_stream(path, key, key_id)`, que delega en `core.streaming.authenticate_stream_file(key, key_id, path)` → `_authenticate_stream(..., sink=None)` con `StreamBodyReader`. **Una sola autenticidad**; sin `read_bounded(4 GiB)` ni `BytesIO` para el caso individual; sin `require_approval()` (residual R-3). El hook determinista de prueba se inyecta en la capa de servicios, nunca en `core/`.
- [REQUISITO CONFIRMADO — CTO-V12-4] `InsufficientSpaceError` se define en `errors/exceptions.py` como subclase directa de `BlackVaultError` y hermana de `UnsupportedFormatError`, y se lanza desde la guarda compartida `files/space.py::ensure_free_space`, **antes** de `AtomicWriter.__enter__` y del `mkstemp` de `decrypt_folder`.
- [REQUISITO CONFIRMADO] La guarda de espacio vive en `files/` (usa `shutil.disk_usage`), no en `core/`; el grafo `cli/ → services/ → {keys/, files/, integrity/, config/} → core/` no se relaja.

### 10.2 Estructura de directorios (incremento)

- [PROPUESTA SUJETA A VALIDACIÓN] Sin crear archivos ahora: se reutilizan `core/streaming.py`, `core/aead.py`, `core/nonce.py`, `core/kdf.py`, `integrity/format.py`, `integrity/verifier.py`, `files/safe_write.py` y `files/io_stream.py`. Cambios previstos: `services/encryption_service.py`, `services/decryption_service.py`, `services/verification_service.py`, `services/info_service.py`, `errors/exceptions.py`, `config/settings.py` (solo si se aprueba D-9), `files/space.py` (nuevo, guarda compartida, CTO-V12-4), `files/paths.py` (D-1 y CTO-V12-5) y `cli/commands/file_info.py` (propagación de clave si se elige D-3 = verificación completa).
- [REQUISITO CONFIRMADO — CTO-V12-5] `output_path_for_encrypt` añade hoy `.enc` (`paths.py:29-31`) y `output_path_for_decrypt` solo recorta `.enc` (`:34-37`), mientras `[11]` usa `_restored` (`:76-78`). La spec exige que `[02]` reconozca `.bvault` y use un sufijo propio y determinista (p. ej. `_file.dec` o equivalente), distinto de `_restored`, registrado antes de Fase 3 (D-10).
- [REQUISITO CONFIRMADO] `docs/spec/` sigue siendo la fuente autoritativa de requisitos; `DECISIONS.md` registra las decisiones de Nivel 1 y 2. D-1 y D-2 ya están registradas allí (`DECISIONS.md:47`).

### 10.3 Formato v2 reutilizado (sin cambios)

[REQUISITO CONFIRMADO] El formato es el de la spec v1.1 §10.3/§12/§15.4, con `kind = 0x01` para archivo individual:

| Campo | Valor v1.2 (idéntico a v1.1) |
|---|---|
| `version` | `0x0002` |
| `kind` | `0x01` archivo individual (`0x02` = carpeta) |
| `flags` | `0x00`, máscara estricta |
| nonce | 12 bytes = `R` aleatorio 32 bits + contador global monótono por clave 64 bits |
| `header_len` | **78 bytes** = `8+2+1+1+1+16+1+12+4+8+4+8+8+4`, derivado de la serialización canónica (prohibido el literal 69) |
| `metadata_len` | `0` (sin manifiesto en archivo individual) |
| AAD | `"BVCHNK01" || H_stream || uint64_be(i) || uint32_be(clen_i)` — desde bytes leídos |
| Commit | `M_commit = "BVCMIT01" || H_stream || uint64_be(chunk_count) || tag_N-1`; `K_commit = HKDF-Expand(PRK, "BLACKVAULT/COMMIT/v1" || key_id || H_stream, 32)`, PRK = clave maestra |
| Presupuesto | 2^32 invocaciones GCM por clave; rotación anticipada; reserva atómica crash-safe; invocación del commit contabilizada |
| Semántica del commit | Completitud de secuencia, **no key commitment** |

[REQUISITO CONFIRMADO] No se modifica ninguna fijación SF-1..SF-5. [PROPUESTA SUJETA A VALIDACIÓN — D-4, confirmación de código] Para `kind = 0x01`, `entry_count` se fija en `0` («sin entradas de manifiesto»); el tamaño lo da `plaintext_len`. Ya lo exigen `streaming.py:81-91` y `format.py:204-205`; su congelación formal sigue en NS-3 (Seguridad). **No altera la longitud de la cabecera ni ninguna fijación.**

### 10.4 Decisión de extensión (explícita y registrada)

- [DECISIÓN DEL CO REGISTRADA — `DECISIONS.md:47`, punto 15, D-1] **Los archivos individuales v2 usan `.bvault`**; `.enc` queda reservado a los archivos v1 de operación única, en solo lectura. No se presenta como propuesta ni se re-pregunta al CO.
- Justificación (documental, ya aceptada por el CO):
  1. [REQUISITO CONFIRMADO] La versión (`0x0002` vs `0x0001`) ya distingue los formatos dentro de la cabecera; la extensión es un rótulo, no el mecanismo de seguridad.
  2. [RECOMENDACIÓN] Unificar `.bvault` como extensión de **toda** la familia streaming evita dos extensiones para un mismo formato y hace que `[06]`/`[07]` reconozcan un contenedor v2 por igual.
  3. [RECOMENDACIÓN] Reutilizar `.enc` para v2 crearía archivos con la misma extensión pero estructuras incompatibles (57 bytes vs 78 bytes, distinto AAD y commit), con riesgo de confusión y de regresión en analizadores.
  4. [RECOMENDACIÓN] `kind = 0x01` (archivo) frente a `kind = 0x02` (carpeta) conserva la distinción funcional dentro del mismo contenedor.
- [REQUISITO CONFIRMADO] La implementación de esta decisión en `files/paths.py` y el sufijo de `[02]` (CTO-V12-5) se registran antes de Fase 3 (D-10). La congelación formal del formato compete a Seguridad (NS-3).

### 10.5 Cota de tamaño del pipeline (CTO-V12-1) — BLOQUEANTE, NO APROBADA

- [HALLAZGO CTO-V12-1 — VERIFICADO] `settings.py:38-40` fija `STREAM_MAX_FILE_SIZE = 2 * 1024 ** 3` (2 GiB) por defecto, sobrecargable por `BLACKVAULT_STREAM_MAX_FILE_SIZE`. La cota se aplica en escritura (`streaming.py:98`, y `_materialize_chunks` en `:75`) y en lectura (`format.py:200`). Un archivo de 5.1 GiB **`Photos-1-005`** sigue siendo rechazado por `UnsupportedFormatError` aunque haya disco: se cumple la forma, no el objetivo (spec §2 y `DECISIONS.md:46`).
- [PROPUESTA SUJETA A DICTAMEN DE SEGURIDAD — D-9; **NO APROBADA**] Opciones:
  - **(a) recomendada) Elevar el default a 8 GiB**, manteniendo `BLACKVAULT_STREAM_MAX_FILE_SIZE` como configurable. Justificación: cubre el caso real de 5.1 GiB con margen, duplica holgura operativa y conserva una cota superior explícita que acota superficie de DoS (C-03/v1.1-8); sigue exigiéndose ≈10.3 GiB libres con factor 2.0 (≈5.2 GiB con factor 1.0), por lo que **no elude la física del disco**.
  - **(b) alternativa) Eliminar la cota** y gobernar el tamaño solo por espacio físico disponible, `MAX_CHUNK_COUNT = 2^32 - 1` y el presupuesto GCM de 2^32. Mayor flexibilidad, menor límite explícito frente a abuso de recursos; por eso se deja a Seguridad.
- [REQUISITO CONFIRMADO] La decisión **no se toma en esta spec** y **no se presenta como aprobada**: compete a Seguridad lo criptográfico/DoS (C-03 de v1.1, `V11-SEC-FINAL-CLOSURE.md` §2.3) y al PM lo operativo (Nivel 2). Se registra como D-9 (§Decisiones pendientes) y su congelación se hace en Fase 3.
- [REQUISITO CONFIRMADO] Mientras no se resuelva, la cota se documenta en la clase «Formato / cota no soportada» de §14.1: el mensaje de cota es legítimo, pero **no debe confundirse con el error de espacio**. Se añade CA-V12-16 y P-V12-15, ambos **PENDIENTES** por falta de espacio y de dictamen.

## 11. Tecnologías recomendadas y justificación

- [REQUISITO CONFIRMADO] **No se introduce ninguna biblioteca nueva** en el diseño: se reutilizan las dependencias ya declaradas en `pyproject.toml` (`cryptography==46.0.7`, `rich==14.2.0`, `PyNaCl==1.6.2`, `pytest==8.4.2`).
- [CANDIDATA A VERIFICAR EN FASE 2] A efectos de **esta spec**, ninguna biblioteca se declara verificada: si la implementación introduce cualquier dependencia nueva (p. ej., un marco de medición o utilidad de verificación streaming), deberá pasar por venv, versión fijada, prueba mínima ejecutada y registro real. La verificación previa de `cryptography 46.0.7` consta en actas de v1.1 y **no se reafirma aquí como acto de esta fase**.
- [REQUISITO CONFIRMADO] Criterio común: sin venv + versión fijada + prueba mínima ejecutada + registro real, la tecnología permanece **CANDIDATA A VERIFICAR EN FASE 2**.
- [RECOMENDACIÓN] No instalar dependencias globales. `/usr/bin/time -l` es herramienta del SO, no dependencia Python.

## 12. Modelo de datos preliminar

- [REQUISITO CONFIRMADO] Cabecera v2 de 78 bytes: `magic` (8), `version` (2), `suite` (1), `kind` (1), `flags` (1), `key_id` (16), `nonce_len` (1), `nonce_prefix` (12), `header_len` (4), `plaintext_len` (8), `chunk_size` (4), `chunk_count` (8), `entry_count` (8), `metadata_len` (4). Big-endian. Sin cambios respecto de v1.1.
- [REQUISITO CONFIRMADO] Contenedor de archivo individual: `cabecera (78)` + `registros por chunk [uint64_be(i) || uint32_be(clen_i) || ciphertext_i || tag_i(16)]` + `registro de cierre [M_commit || commit_tag]`. Sin manifiesto (`metadata_len = 0`).
- [PROPUESTA SUJETA A VALIDACIÓN — D-4, confirmación de código] `entry_count = 0` para `kind = 0x01`. Ya implementado; congelación formal en NS-3.
- [REQUISITO CONFIRMADO] La clave nunca viaja dentro del archivo cifrado; solo su `key_id` público.
- [REQUISITO CONFIRMADO] `.enc` v1 conserva su cabecera de 57 bytes y su analizador separado.
- [REQUISITO CONFIRMADO] La cota de tamaño (§10.5) **no es un campo del formato**: es una frontera operativa de `settings.py`; cambiarla no altera la cabecera ni SF-1..SF-5.

## 13. APIs e integraciones

- [REQUISITO CONFIRMADO] No se requieren APIs externas ni envío de claves o secretos a terceros.
- [REQUISITO CONFIRMADO] Integración con el RNG del SO (nonce, claves, temporales) y con el sistema de archivos (`disk_usage`, `mkstemp`, `fsync`, `os.replace`).
- [REQUISITO CONFIRMADO] Contrato interno: `services/*` → `core.streaming.encrypt_stream_to_file(..., kind=KIND_FILE)` / `decrypt_stream_to_file(...)`; `services/*` → `integrity.verifier.verify_v2_stream(path, key, key_id)` → `core.streaming.authenticate_stream_file(key, key_id, path)` para `[06]`/`[07]`. Una sola autenticidad.
- [REQUISITO CONFIRMADO — CTO-V12-4] Contrato interno de espacio: `files.space.ensure_free_space(destination, estimated, factor)` → `InsufficientSpaceError`, invocado por `[01]`, `[02]`, `[10]`/`[11]` antes de cualquier temporal.
- [PROPUESTA SUJETA A VALIDACIÓN — BA-V12-03] La interfaz de verificación streaming expone `valid`, `header` y `chunk_count`, sin entregar contenido a la CLI. Para medición se define un **entrypoint no interactivo de banco** en la capa de servicios (no en `core/`), con un hook inyectable (`bv_v12_measure`) que recibe el servicio ya construido; su forma de comando se fija en §19.1 y su existencia se implementa en Fase 4. Hoy **no existe**: es diseño, no evidencia de ejecución.
- [RECOMENDACIÓN] Definir una interfaz estable CLI↔núcleo para probar sin terminal; el menú interactivo no se usa para medir.

## 14. Consideraciones de UX/UI

- [REQUISITO CONFIRMADO] Se conservan banner, colores, menú numerado, progreso y mensajes diferenciados.
- [REQUISITO CONFIRMADO] Antes de cifrar un archivo grande se muestra tamaño, destino y la comprobación de espacio; si la guarda falla, se muestra el mensaje de `InsufficientSpaceError`. Si falla la cota (§10.5) mientras no se dicte, se muestra el mensaje de formato/cota, **nunca el de espacio**.
- [REQUISITO CONFIRMADO] El error de espacio **no debe poder confundirse** con «formato o cota no soportada» ni con «clave incorrecta o archivo manipulado». El mensaje incluye el factor activo `F` leído de `BLACKVAULT_SPACE_FACTOR`.

### 14.1 Tabla de clasificación de mensajes (actualización v1.2)

| Clase | Casos incluidos | Mensaje observable | Criterios / pruebas |
|---|---|---|---|
| **Formato / cota no soportada** | Versión desconocida, suite, `flags`, `kind` inválido, `header_len` incoherente, `chunk_size = 0`, cotas excedidas —**incluida la cota de 2 GiB de CTO-V12-1 mientras D-9 no se dicte**— | «Formato o cota no soportada; no se realizó ninguna operación.» (`UnsupportedFormatError`) | CA-V12-01, CA-V12-03, CA-V12-11, CA-V12-12, CA-V12-16; P-V12-01, P-V12-03, P-V12-10, P-V12-15 |
| **Autenticidad / integridad** | Clave incorrecta, tag inválido, truncado, reordenamiento, duplicación, commit inválido o reutilizado, bytes añadidos, archivo vacío manipulado | «Clave incorrecta o archivo manipulado; verificación fallida, no se generó salida.» (`AuthenticationError`), uniforme (C-08) | CA-V12-05, CA-V12-08, CA-V12-09; P-V12-05, P-V12-06, P-V12-08, P-V12-12 |
| **Espacio insuficiente — NUEVO** | Espacio libre por debajo de la guarda; imposibilidad de determinar `disk_usage` | Operativo: «Espacio insuficiente: se requieren X GiB (factor actual F), hay Y GiB libres en Z. Libere al menos (X−Y) GiB o elija otro destino. No se realizó ninguna operación.» (`InsufficientSpaceError`) | CA-V12-10, CA-V12-11, CA-V12-12; P-V12-10, P-V12-REAL (si se ejecuta) |
| **Estado del producto** | Barrera, sobreescritura sin confirmación, tipos no regulares, interrupción, fallo de promoción atómica | Operativo y específico, distinto de las anteriores | CA-V12-06, CA-V12-14, CA-V12-15; P-V12-11, P-V12-14 |

[PROPUESTA SUJETA A DICTAMEN DE SEGURIDAD — NS-1] La nueva clase «Espacio insuficiente» debe ser aprobada por Seguridad: su separación de «Formato/cota» es obligatoria por requisito del CO, pero el texto exacto y su exposición de cifras deben dictaminarse para no convertirse en oráculo. No revela secretos.

[REQUISITO CONFIRMADO — trazabilidad BA-V12-05] La tabla es la referencia única de clasificación; la cuarta columna restaura el criterio de v1.1 §14.1. El caso de archivo vacío (P-V12-12) se rige por **CA-V12-05 y CA-V12-15** en v1.2; «F-07» es el identificador del hallazgo de v1.1 ya **CERRADO** (`V11-SEC-FINAL-CLOSURE.md:112`, evidencia C7-EMPTY / `test_v11_streaming.py:120`) y **no es un CA de v1.2**.

## 15. Requisitos de seguridad

### 15.1 Modelo de amenazas

- [REQUISITO CONFIRMADO] Se mantienen las amenazas de v1.0/v1.1: nonce reutilizado, manipulación de ciphertext y AAD, truncado, reordenamiento, commit inválido, archivos parciales, fuga de secretos en logs.
- [REQUISITO CONFIRMADO] Amenaza nueva: que un error de espacio se informe como error de formato y lleve al usuario a repetir operaciones inútilmente o a culpar al contenido. Se mitiga con la clase dedicada.
- [REQUISITO CONFIRMADO — CTO-V12-1] Amenaza operativa: una cota de 2 GiB mal clasificada como formato, o una ampliación sin control que permita abuso de recursos (C-03/v1.1-8). Se mitiga con dictamen de Seguridad (D-9), medición >2 GiB (CA-V12-16) y conservación de la guarda de espacio.
- [REQUISITO CONFIRMADO] La clase de espacio no debe incluir claves, rutas de claves ni detalles criptográficos; solo cifras de espacio y ruta de destino.

### 15.2 Estado del bloqueo criptográfico

- [REQUISITO CONFIRMADO] El formato v2 está aprobado y sus fijaciones cerradas (`V11-SEC-FINAL-CLOSURE.md`); **esa aprobación cubre el formato y `[10]`/`[11]`, no automáticamente su extensión a `[01]`/`[02]`**. Esta spec no cierra ningún hallazgo ni condición por sí misma.
- [REQUISITO CONFIRMADO] Requiere dictamen de Seguridad previo a implementar: uso del pipeline en `[01]`/`[02]`, nueva clase de error, verificación streaming en `[06]`, el factor de espacio (NS-2) y **la cota de tamaño (D-9/CTO-V12-1)**.
- [REQUISITO CONFIRMADO] D-1 y D-2 están cerradas por el CO (`DECISIONS.md:47`); **no se reescalan**. El único residual de D-2 es NS-2.

### 15.3 Controles confirmados

- [REQUISITO CONFIRMADO] AES-256-GCM; RNG del SO; sin algoritmos propios; clave nunca dentro del archivo; validación antes de entregar salida; sin secretos en logs; analizador separado para v1; mensaje uniforme para autenticidad (C-08).
- [REQUISITO CONFIRMADO] Presupuesto 2^32 y reserva atómica del contador se aplican igual a archivos individuales: cada operación consume nonces de la misma reserva global por clave.

### 15.4 Fijaciones obligatorias y nuevas propuestas

- [REQUISITO CONFIRMADO] Permanecen intactas SF-1 (nonce global 32+64), SF-2 (presupuesto 2^32 y reserva atómica), SF-3 (commit HKDF desde clave maestra), SF-4 (`header_len = 78` derivado), SF-5 (manifiesto en flujo; en archivo individual `metadata_len = 0`). Cualquier cambio reabre el dictamen.
- [PROPUESTA SUJETA A DICTAMEN DE SEGURIDAD] NS-1: nueva clase `InsufficientSpaceError` y su texto (§14.1).
- [PROPUESTA SUJETA A DICTAMEN DE SEGURIDAD] **NS-2 — único residual de la decisión D-2**, ya cerrada en producto por el CO (`DECISIONS.md:47`): factor de espacio configurable `BLACKVAULT_SPACE_FACTOR` con mínimo 1.0. El default ≈2× + 64 MiB no se reabre.
- [REQUISITO CONFIRMADO / NS-3 a Seguridad] Extensión `.bvault` para v2 individual: **D-1 decidida por el CO** (`DECISIONS.md:47`); la congelación formal del formato y de `entry_count = 0` (D-4) sigue en Seguridad.
- [PROPUESTA SUJETA A DICTAMEN DE SEGURIDAD] NS-4: verificación streaming en `[06]`/`[07]` para eliminar la materialización en RAM (residual R-1), vía `authenticate_stream_file` sin segunda autenticidad.
- [PROPUESTA SUJETA A DICTAMEN DE SEGURIDAD] **NS-5 / D-9: cota de tamaño (CTO-V12-1)**, §10.5. Afecta a C-03/v1.1-8 y a la decisión v1.1-8 (`DECISIONS.md:43`). **No aprobada.**

## 16. Riesgos técnicos y operativos

| # | Riesgo | Clasificación | Mitigación |
|---|---|---|---|
| R-1 | Espacio físico insuficiente: 2.5 GiB (hoy 1.8 GiB) frente a 5.1 GiB | [REQUISITO CONFIRMADO] | No inventar capacidad; mensaje claro; usuario libera espacio. **Bloqueante para la prueba real.** |
| R-2 | Factor <2 reduce el margen y puede fallar a mitad de operación | Residual **NS-2** de D-2, a Seguridad (producto ya decidido por CO, `DECISIONS.md:47`) | Mínimo 1.0; documentar que aun con 1.0 hacen falta ≈5.2 GiB; default 2.0 sin cambio |
| R-3 | Materialización del contenedor en `[06]` (R-1 de v1.1) para archivos >4 GiB | [REQUISITO CONFIRMADO] | `authenticate_stream_file` (§7.3), CA-V12-08, NS-4 |
| R-4 | Confusión por dos extensiones con distinto formato interno | D-1 cerrada por CO (`DECISIONS.md:47`); congelación NS-3 en Seguridad | `.bvault` para v2, `.enc` solo v1; versión en cabecera manda |
| R-5 | Regresión: `[10]`/`[11]` o `.enc` v1 dejen de funcionar | [REQUISITO CONFIRMADO] | Regresión obligatoria en el plan de pruebas, incluida `Photos-1-005` |
| R-6 | Error de espacio vuelto a enmascarar como formato | [REQUISITO CONFIRMADO] | Guarda compartida `files/space.py` y clase dedicada; CA-V12-10 |
| R-7 | Creencia de que el tipo de archivo está filtrado | [REQUISITO CONFIRMADO] | Documentar que no hay filtro; fixtures renombradas de §19.1; CA-V12-03 |
| R-8 | Operaciones muy largas con interrupción | [RECOMENDACIÓN] | Progreso por chunks; temporales y limpieza; sin salida parcial |
| R-9 | Fuga de secretos en logs | [REQUISITO CONFIRMADO] | Sembrar nonce/etiqueta y buscar en hex y Base64 |
| R-10 | Limitación de permisos en Windows | [REQUISITO CONFIRMADO] | Primera entrega macOS; reevaluar en entrega multiplataforma |
| R-11 | Techo de 2 GiB (CTO-V12-1) deja fuera el caso real | **BLOQUEANTE**, Nivel 2 + Seguridad | §10.5; D-9; CA-V12-16 y P-V12-15 PENDIENTES |
| R-12 | Colisión de sufijos entre `[02]` y `[11]` (CTO-V12-5) | [REQUISITO CONFIRMADO] | `paths.py` distingue `.bvault`/`.enc` y sufijo determinista propio (D-10) |
| R-13 | Cambio del archivo fuente entre `stat` y lectura | [OBSERVADO — CTO §6 R-8] | `_encrypt_into` detecta `seen != count or running != total` (`streaming.py:137-138`) y limpia el temporal, pero hoy clasifica como `UnsupportedFormatError`; valorar reclasificación con Seguridad/PM |

## 17. Dependencias

- [REQUISITO CONFIRMADO] Dependencias ya declaradas: `cryptography`, `rich`, `PyNaCl`, `pytest` (versiones en `pyproject.toml`). Ninguna nueva requerida por el diseño.
- [REQUISITO CONFIRMADO] Sistema operativo: RNG, `shutil.disk_usage`, `tempfile.mkstemp`, `os.replace`, `fsync`, `/usr/bin/time -l` (macOS) o `-v` (Linux) para medición.
- [REQUISITO CONFIRMADO] Herramientas de evidencia: `shasum -a 256` / `sha256sum`, `df -h`, `du -sh`, `mkfile`/`dd`, `/usr/bin/time`, `pytest`.
- [REQUISITO CONFIRMADO] Configuración operativa: `BLACKVAULT_SPACE_FACTOR` (D-2, decidida; mecanismo a congelar en Fase 3) y `BLACKVAULT_STREAM_MAX_FILE_SIZE` (CTO-V12-1, D-9, **sin decidir**).
- [REQUISITO CONFIRMADO] Espacio de disco suficiente: **dependencia física externa**, no satisfacible por software.
- [CANDIDATA A VERIFICAR EN FASE 2] Cualquier biblioteca nueva que se introduzca durante la implementación.

## 18. Criterios de aceptación

[REQUISITO CONFIRMADO] Todos los criterios son verificables **en su diseño de prueba**; ninguno se da por superado en esta spec. Su ejecución exige dictamen de Seguridad, autorización operativa, bibliotecas verificadas en su caso y espacio físico suficiente.

- **CA-V12-01** [MEDIBLE] Un archivo de **200 MiB** se cifra y descifra con SHA-256 del recuperado idéntico al del original. Evidencia: comando, hash original, hash recuperado, código de salida, SO y versión de dependencias.
- **CA-V12-02** [MEDIBLE] Un archivo de **>1 GiB** (p. ej. 1.3 GiB) se cifra y descifra con hash idéntico. Durante ambas operaciones, `RSS_pico ≤ 4 × chunk_size + 64 MiB`, con valor observado medido según §19.1.
- **CA-V12-03** [MEDIBLE] Se aceptan sin rechazo por tipo los cinco fixtures definidos en §19.1 (binario, ISO, ZIP, HEIC, MP4), incluido al menos uno >64 MiB. No existe mensaje de «formato no soportado» para contenido válido y no se realiza sniffing.
- **CA-V12-04** [MEDIBLE] Una carpeta con **videos grandes** (varios archivos >64 MiB) se cifra y restaura con `[10]`/`[11]`, árbol y hashes idénticos. Regresión de CA-V11-02.
- **CA-V12-05** [MEDIBLE] Se rechazan sin salida y con el **mismo mensaje uniforme de autenticidad**: clave incorrecta, manipulación de un chunk, truncado de chunk y de commit, reordenamiento de dos chunks, `commit_tag` inválido/reutilizado y manipulación del archivo vacío (N=1).
- **CA-V12-06** [MEDIBLE] En ningún caso de fallo anterior existe salida definitiva, ni temporal huérfano; se registra inspección del directorio antes y después.
- **CA-V12-07** [MEDIBLE] Un `.enc` v1 se abre con la nueva versión: SHA-256 idéntico, bytes del original intactos, sin archivo convertido. Sin degradación.
- **CA-V12-08** [MEDIBLE] `[06]` reconoce un archivo individual v2 y verifica **autenticidad completa** vía `authenticate_stream_file`, sin segunda implementación: íntegro → `valid = True`; chunk o commit manipulado → `valid = False` con mensaje uniforme. Sin materialización en RAM: se ejecuta sobre >1 GiB con RSS dentro del umbral de CA-V12-02, medido según §19.1.
- **CA-V12-09** [MEDIBLE] `[07]` reconoce un archivo individual v2 y **no presenta como fiables** los campos de un archivo manipulado: verifica autenticidad completa con clave o los marca explícitamente como «sin verificar» (D-3).
- **CA-V12-10** [MEDIBLE] Con espacio insuficiente controlado, la operación falla con `InsufficientSpaceError` cuyo mensaje contiene **requerido, disponible, factor F y acción sugerida**, y es **distinto** del mensaje de `UnsupportedFormatError` y de `AuthenticationError`. No se crea ningún temporal. Válido también para la rama `OSError` de `disk_usage`.
- **CA-V12-11** [MEDIBLE] Guarda por defecto (decisión D-2 ya registrada): con `BLACKVAULT_SPACE_FACTOR=2.0`, un volumen de 5.1 GiB exige ≈10.3 GiB libres; se comprueba `factor * estimated + 64 MiB`. Con `BLACKVAULT_SPACE_FACTOR=1.0` exige ≈5.2 GiB; con `<1.0` se rechaza con mensaje operativo. Se documenta que ambos superan el espacio real disponible.
- **CA-V12-12** [MEDIBLE] **Verdad física:** se registra `df -h` antes de la operación y se afirma explícitamente que con 2.5 GiB (o 1.8 GiB) no es posible cifrar 5.1 GiB; la herramienta no genera el contenedor ni lo simula.
- **CA-V12-13** [MEDIBLE] No aparecen claves, contraseñas, nonces ni etiquetas en logs ni reportes: se siembran valores conocidos y se buscan en hex y Base64 en todos los artefactos.
- **CA-V12-14** [MEDIBLE] La promoción atómica solo ocurre tras verificar tags y commit: se fuerza un fallo en el último chunk y se comprueba que no hay salida definitiva (CA-V12-06) y que el temporal se limpia.
- **CA-V12-15** [MEDIBLE] Cada caso registra comando, entrada, salida, código de salida, hash cuando aplique, `df -h` previo en pruebas de espacio, RSS observado frente al umbral cuando aplique, SO y versión real de dependencias. Sin ese registro no se considera aprobado.
- **CA-V12-16** [MEDIBLE — **PENDIENTE POR ESPACIO FÍSICO Y DICTAMEN D-9**] Un archivo **>2 GiB** (fixture individual de 2.5 GiB para `[01]`/`[02]`; caso real de 5.1 GiB para `[10]`/`[11]`) se cifra, verifica y restaura **sin `UnsupportedFormatError` de cota**, con hash idéntico y RSS dentro del umbral. Exige la cota dictaminada en §10.5 y espacio libre ≥ el exigido por la guarda. **Estado: PENDIENTE; no se afirma ejecución ni aprobación de la cota.** Evidencia: P-V12-15 y P-V12-REAL.

## 19. Estrategia de pruebas

[PROPUESTA SUJETA A VALIDACIÓN — plan, **no ejecutado** en esta spec.]

### 19.1 Comandos y evidencia exigida

**0) Entorno y espacio (evidencia obligatoria antes de cualquier prueba):**

```bash
PYTHONPATH=src .venv/bin/python -m pip show cryptography pytest rich PyNaCl | grep -E '^(Name|Version):'
df -h <HOME>/Downloads
```

**1) Fixtures individuales — BA-V12-04.** No hay sniffing de contenido: las cinco clases se construyen como **archivos binarios renombrados con la extensión correspondiente**; la extensión es solo un rótulo, tal como declara §6.2. Se genera al menos uno >64 MiB; los de 200 MiB y 1.3 GiB sirven además para CA-V12-01/02.

```bash
mkfile -n 200m  /tmp/bv-v12-fixtures/200m.bin          # macOS; en Linux: dd if=/dev/zero of=... bs=1m count=200
mkfile -n 1300m /tmp/bv-v12-fixtures/1300m.bin
mkfile -n 70m   /tmp/bv-v12-fixtures/large.bin         # >64 MiB
cp /tmp/bv-v12-fixtures/200m.bin /tmp/bv-v12-fixtures/sample.iso
cp /tmp/bv-v12-fixtures/200m.bin /tmp/bv-v12-fixtures/sample.zip
cp /tmp/bv-v12-fixtures/200m.bin /tmp/bv-v12-fixtures/sample.heic
cp /tmp/bv-v12-fixtures/200m.bin /tmp/bv-v12-fixtures/sample.mp4
cp /tmp/bv-v12-fixtures/large.bin /tmp/bv-v12-fixtures/sample-large.mp4   # >64 MiB
shasum -a 256 /tmp/bv-v12-fixtures/*                    # línea base
```

[REQUISITO CONFIRMADO] Estas fixtures **no pretenden ser contenido ISO/ZIP/HEIC/MP4 válido**: prueban que no existe detección por magic bytes ni filtro por extensión. Si se desea una fixture de contenido real, se añade como complemento, nunca como requisito de CA-V12-03.

**2) Entrypoint no interactivo y punto de inyección — BA-V12-03.** Se define un módulo de banco `blackvault.bench` en la capa de servicios (Fase 4; **hoy no existe**, es diseño). Acepta `--op encrypt|decrypt|verify`, `--input`, `--output`, `--keystore` y `--hook bv_v12_measure`; el hook se inyecta en el servicio, nunca en `core/` (§10.1, RNF-V12-10). **No se abre el menú interactivo**: cualquier uso de `python -m blackvault` para medir queda prohibido por medir el arranque, no la operación.

```bash
# Cifrado de 1.3 GiB con medición de RSS (macOS); en Linux usar /usr/bin/time -v y grep 'Maximum resident set size'
/usr/bin/time -l env PYTHONPATH=src .venv/bin/python -m blackvault.bench \
  --op encrypt \
  --input /tmp/bv-v12-fixtures/1300m.bin \
  --output /tmp/bv-v12-fixtures/1300m.bvault \
  --keystore /tmp/bv-v12-keys \
  --hook bv_v12_measure 2>&1 | grep 'maximum resident set size'

# Verificación streaming [06] sobre el mismo contenedor
/usr/bin/time -l env PYTHONPATH=src .venv/bin/python -m blackvault.bench \
  --op verify --input /tmp/bv-v12-fixtures/1300m.bvault \
  --keystore /tmp/bv-v12-keys --hook bv_v12_measure 2>&1 | grep 'maximum resident set size'
```

[REQUISITO CONFIRMADO] Registro exigido: valor de `maximum resident set size` (bytes), `chunk_size` efectivo y umbral `4 × chunk_size + 64 MiB`, hash SHA-256 antes/después y código de salida. Una alternativa equivalente es una fixture `pytest` (`bv_v12_rss_probe`) que inyecte el mismo hook y llame al servicio directamente; en ambos casos el comando es explícito y reproducible.

**3) Factor de espacio — BA-V12-06.** Nombre y mecanismo fijados (`BLACKVAULT_SPACE_FACTOR`, leído en `config/settings.py`, default 2.0, mínimo 1.0; congelación en Fase 3):

```bash
BLACKVAULT_SPACE_FACTOR=2.0 PYTHONPATH=src .venv/bin/python -m blackvault.bench --op encrypt --input /tmp/bv-v12-fixtures/200m.bin --output /tmp/bv-v12-fixtures/200m.bvault --keystore /tmp/bv-v12-keys
BLACKVAULT_SPACE_FACTOR=1.0 PYTHONPATH=src .venv/bin/python -m blackvault.bench --op encrypt --input /tmp/bv-v12-fixtures/200m.bin --output /tmp/bv-v12-fixtures/200m-f1.bvault --keystore /tmp/bv-v12-keys
BLACKVAULT_SPACE_FACTOR=0.9 PYTHONPATH=src .venv/bin/python -m blackvault.bench --op encrypt --input /tmp/bv-v12-fixtures/200m.bin --output /tmp/bv-v12-fixtures/200m-bad.bvault --keystore /tmp/bv-v12-keys   # rechazo operativo; sin temporales
```

**4) Cota >2 GiB — CTO-V12-1 (PENDIENTE):** solo después de dictaminar D-9 y de liberar espacio; no se ejecuta en esta fase.

```bash
# Solo cuando df -h acredite espacio suficiente y D-9 esté resuelta
BLACKVAULT_STREAM_MAX_FILE_SIZE=8589934592 PYTHONPATH=src .venv/bin/python -m blackvault.bench \
  --op encrypt --input /tmp/bv-v12-fixtures/2500m.bin --output /tmp/bv-v12-fixtures/2500m.bvault \
  --keystore /tmp/bv-v12-keys --hook bv_v12_measure
```

**5) Regresión, secretos y suite:**

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q
grep -Ei '<nonce-hex>|<tag-base64>|<password>' logs/blackvault.log || echo 'OK: sin secretos'
```

**Evidencia exigida por caso:** comando literal, entrada, salida observada, código de salida, hash cuando aplique, `df -h` previo en pruebas de espacio, valor de RSS observado frente al umbral, SO y versiones reales. La duración es dato informativo, no criterio.

### 19.2 Casos v1.2

| ID | Caso | Resultado esperado | CA |
|---|---|---|---|
| P-V12-01 | 200 MiB: cifrar, verificar, restaurar | Hash idéntico; RSS plano | CA-V12-01 |
| P-V12-02 | 1.3 GiB: cifrar, verificar, restaurar (§19.1 entrypoint no interactivo) | Hash idéntico; RSS ≤ umbral | CA-V12-02, CA-V12-08 |
| P-V12-03 | Cinco fixtures ISO/ZIP/HEIC/MP4 renombradas, una >64 MiB | Aceptadas; sin mensaje de formato; sin sniffing | CA-V12-03 |
| P-V12-04 | Carpeta con videos grandes `[10]`/`[11]` | Árbol y hashes idénticos | CA-V12-04 |
| P-V12-05 | Clave incorrecta, manipulación, truncado, reordenamiento, commit inválido | Rechazo uniforme, sin salida | CA-V12-05, CA-V12-06 |
| P-V12-06 | Reordenar/duplicar chunks y añadir bytes tras el commit | Rechazo uniforme, sin salida | CA-V12-05 |
| P-V12-07 | `.enc` v1 con la nueva versión | Hash idéntico, bytes intactos, sin conversión | CA-V12-07 |
| P-V12-08 | `[06]` sobre v2 íntegro y sobre v2 manipulado (vía `authenticate_stream_file`) | `valid=True` / `valid=False` uniforme; RSS ≤ umbral | CA-V12-08 |
| P-V12-09 | `[07]` sobre v2 íntegro y manipulado | Campos verificados con clave o marcados «sin verificar» | CA-V12-09 |
| P-V12-10 | Espacio insuficiente controlado, con `BLACKVAULT_SPACE_FACTOR` 2.0/1.0/0.9 | `InsufficientSpaceError` con requerido/disponible/acción; sin temporales; rechazo de <1.0 | CA-V12-10, CA-V12-11 |
| P-V12-11 | Fallo en el último chunk | Sin salida ni temporales; `fsync`/`replace` según traza | CA-V12-14 |
| P-V12-12 | Archivo vacío (N=1), íntegro y manipulado | Cifra/descifra con hash idéntico; manipulación rechazada. Regresión de F-07 (v1.1, ya cerrada) | CA-V12-05, CA-V12-15 |
| P-V12-13 | Búsqueda de secretos sembrados en logs | Sin coincidencias en hex ni Base64 | CA-V12-13 |
| P-V12-14 | Suite completa `pytest -q` | 0 fallos, 0 SKIP nuevos | Todas |
| P-V12-15 | Archivo >2 GiB (2.5 GiB individual; 5.1 GiB vía `[10]`/`[11]`) | Sin `UnsupportedFormatError` de cota; hash idéntico; RSS ≤ umbral. **PENDIENTE** hasta D-9 y espacio | CA-V12-16 |
| P-V12-REAL | **Carpeta** `Photos-1-005` con `[10]`/`[11]` (§19.3) | Árbol, 1326/1326 archivos y hashes idénticos; `[06]` correcto. **PENDIENTE** por espacio | CA-V12-04, CA-V12-12, CA-V12-16 |

[REQUISITO CONFIRMADO — BA-V12-05] `P-V12-REAL` se incluye aquí y en §19.3; su CA correcto en la tabla es CA-V12-04/CA-V12-12/CA-V12-16, no un identificador de hallazgo de v1.1.

### 19.3 Prueba real sobre la carpeta `Photos-1-005` — PENDIENTE

- **[PENDIENTE — NO EJECUTADA]** `P-V12-REAL`: cifrar la **carpeta** `<HOME>/Downloads/Photos/Photos-1-005` (1326 archivos regulares, 5.1 GiB, 0 symlinks) con **`[10] Encrypt Folder`** y restaurarla con **`[11] Decrypt Folder`**, verificando el contenedor con `[06]`. **`Photos-1-005` NO es un archivo individual y NO se procesa con `[01]`/`[02]`.** Los beneficios de `[01]`/`[02]` se demuestran con los fixtures individuales de §19.2 (P-V12-01..03, P-V12-15).
- **Condición previa obligatoria:** el **usuario debe liberar espacio**. Con 2.5 GiB libres en el momento del fallo y 1.8 GiB al redactar esta spec, la guarda por defecto exige ≈10.3 GiB y, aun con factor 1.0, ≈5.2 GiB. Además debe resolverse D-9 (cota >2 GiB, §10.5). **Esta spec no afirma que la prueba se haya ejecutado ni que vaya a pasar.**
- **Criterio previo:** `df -h` debe mostrar espacio libre ≥ el exigido por la guarda configurada **antes** de invocar `[10]`; si no, se documenta el rechazo con `InsufficientSpaceError` y se detiene. Si el espacio basta pero D-9 sigue sin dictaminarse, se documenta el rechazo por cota con `UnsupportedFormatError`, sin confundirlo con espacio.
- **Evidencia a capturar cuando se ejecute (en su momento):** `df -h` previo y posterior, comando literal con `[10]`/`[11]`, `key_id`, hash/árbol del original y del recuperado (1326/1326), salida de `[06]`, RSS y versión de dependencias.
- [REQUISITO CONFIRMADO] Registrarlo en `DECISIONS.md` y en el acta de QA correspondiente solo cuando ocurra, nunca por adelantado.

### 19.4 Matriz CA ↔ pruebas

| Criterio | Pruebas |
|---|---|
| CA-V12-01 | P-V12-01 |
| CA-V12-02 | P-V12-02 |
| CA-V12-03 | P-V12-03 |
| CA-V12-04 | P-V12-04, **P-V12-REAL** |
| CA-V12-05, CA-V12-06 | P-V12-05, P-V12-06, P-V12-11, P-V12-12 |
| CA-V12-07 | P-V12-07 |
| CA-V12-08 | P-V12-02, P-V12-08 |
| CA-V12-09 | P-V12-09 |
| CA-V12-10 | P-V12-10, **P-V12-REAL** (si se ejecuta) |
| CA-V12-11, CA-V12-12 | Evidencia `df -h` + P-V12-10 + **P-V12-REAL** (si se ejecuta) |
| CA-V12-13 | P-V12-13 |
| CA-V12-14 | P-V12-11 |
| CA-V12-15 | Todas |
| CA-V12-16 | **P-V12-15, P-V12-REAL — ambas PENDIENTES** |

## 20. Fases de implementación

[PROPUESTA SUJETA A VALIDACIÓN — **no autorizada**.]

- **Fase 1 — Especificación v1.2:** este documento. Solo documentos.
- **Fase 1b — Revisiones:** BA/CTO sobre la spec; resolución documental sin implementar (anexo al final). D-1 y D-2 **ya están registradas** en `DECISIONS.md:47`; no se reescalan.
- **Puerta de Seguridad — BLOQUEANTE:** dictamen que resuelva NS-1, NS-2 (único residual de D-2), NS-3, NS-4, **NS-5/D-9 (cota de 2 GiB)** y la extensión del pipeline a `[01]`/`[02]`.
- **Puerta operativa — BLOQUEANTE:** autorización del CO/PM para escribir código. `DECISIONS.md` ya registra D-1/D-2; deben resolverse D-3..D-10 y registrarse las decisiones Nivel 2 (sufijo de `[02]`, cota).
- **Fase 2 — Verificación de entorno:** venv, versiones fijadas, pruebas mínimas; cualquier biblioteca nueva queda **CANDIDATA A VERIFICAR EN FASE 2** hasta registrar evidencia real.
- **Fase 3 — Congelación del diseño:** extensión `.bvault` (D-1, ya decidida), `entry_count = 0` (D-4), contrato `authenticate_stream_file`/`verify_v2_stream` (NS-4), texto del error de espacio (NS-1), **nombre y mecanismo de `BLACKVAULT_SPACE_FACTOR` (D-2, sin reabrir la decisión del CO: variable de entorno leída en `config/settings.py`, default 2.0, mínimo 1.0, rechazo operativo de <1.0)**, sufijo determinista de `[02]` (D-10) y **cota de tamaño (D-9, solo con dictamen de Seguridad)**. **Si se modifica SF-1..SF-5 se reabre el dictamen.**
- **Fase 4 — Implementación modular:** adaptar servicios; extraer `files/space.py` con `InsufficientSpaceError` (CTO-V12-4); ajustar `paths.py` (CTO-V12-5); envoltorio `authenticate_stream_file` sin segunda autenticidad (CTO-V12-2); propagación de clave para `[07]` si D-3 elige verificación (CTO-V12-3); reutilizar `core/streaming.py` sin cambiar el formato.
- **Fase 5 — Pruebas:** suite original + P-V12-01..15; QA, Seguridad y Code Review. P-V12-15 queda **PENDIENTE** hasta D-9 y espacio.
- **Fase 6 — Documentación final:** README, limitaciones, guía de espacio y de la cota configurada.
- **Fase 7 — Prueba real (P-V12-REAL):** **solo tras liberar espacio y dictaminar D-9**; se ejecuta con `[10]`/`[11]`; auditoría independiente y, solo con autorización expresa, publicación.

## 21. Estimación de complejidad y esfuerzo

[PROPUESTA SUJETA A VALIDACIÓN — preliminar, no aprobada.]

| Entregable | Complejidad | Observación |
|---|---|---|
| Spec v1.2 de 22 secciones (v1.2-r2) | Media | Este documento; incluye anexo de resolución BA/CTO. |
| Dictamen de Seguridad (NS-1..NS-5) | Media-alta | Bloqueante; no cerrado aquí. NS-2 es el único residual de D-2; NS-5 es la cota. |
| Adaptación `[01]`/`[02]` al pipeline v2 | Media | Reutiliza `core/streaming.py`; sin cambios de formato; cota sujeta a D-9. |
| `InsufficientSpaceError` y guarda compartida `files/space.py` | Baja-media | Extrae `folder_service.py:55-66`; texto sujeto a NS-1. |
| Verificación streaming en `[06]`/`[07]` | Media | Cierra el residual R-1 para archivo individual; sin segunda autenticidad. |
| Rutas `paths.py` y sufijo de `[02]` | Baja | D-1 decidida; sufijo Nivel 2 (D-10). |
| Criterios y plan de pruebas | Media | 16 casos + P-V12-REAL; entrypoint no interactivo y fixtures definidos. |
| Documentación y auditoría | Media | README, guía de espacio y de cota. |

- [PROPUESTA SUJETA A VALIDACIÓN] Esfuerzo en unidades concretas: a fijar por el PM tras resolver D-3..D-10 y medir rendimiento real. Este Spec Writer no fija cifras sin base verificada.
- [SUPUESTO] El factor de incertidumbre dominante es el dictamen de Seguridad (incluida la cota) y la disponibilidad de espacio físico, no la dificultad técnica del reutilizado del pipeline.

## 22. Definition of Done

- [REQUISITO CONFIRMADO] El entregable de esta tarea está completo cuando:
  1. Existe `docs/spec/BLACKVAULT-V1.2-SPEC.md` con **las 22 secciones numeradas y con los nombres de la spec v1.0/v1.1**.
  2. Todo contenido está etiquetado con REQUISITO CONFIRMADO, DECISIÓN DEL CO REGISTRADA, SUPUESTO, RECOMENDACIÓN, PROPUESTA SUJETA A VALIDACIÓN o PROPUESTA SUJETA A DICTAMEN DE SEGURIDAD; **ninguna biblioteca se declara verificada** y todas son CANDIDATA A VERIFICAR EN FASE 2.
  3. Se declara que **no hay filtro por tipo de archivo**, que `Photos-1-005` es una carpeta procesada por `[10]`/`[11]` y que la causa del rechazo fue espacio (más el techo de 2 GiB), no formato de contenido.
  4. `[01]`/`[02]` usan el mismo pipeline v2 sin cambios de fijaciones SF-1..SF-5, sin acumular payload en memoria y con promoción atómica tras verificar tags y commit; la cota de tamaño se reconoce y su decisión queda a Seguridad (D-9), **no aprobada**.
  5. Se aplica la extensión `.bvault` como **decisión del CO registrada** (`DECISIONS.md:47`) y se conserva la lectura de `.enc` v1 sin degradación.
  6. `[06]`/`[07]` reconocen v2 individual; `[06]` usa `authenticate_stream_file` sin segunda autenticidad; `[07]` verifica con clave o marca «sin verificar» (D-3).
  7. Existe `InsufficientSpaceError` especificada con requerido/disponible/acción, separada de `UnsupportedFormatError`; la guarda por defecto ≈2× + 64 MiB y `BLACKVAULT_SPACE_FACTOR` (mínimo 1.0) constan como **decisión del CO registrada**, con **NS-2 como único residual** a dictamen de Seguridad.
  8. Se advierte explícitamente que con 2.5 GiB (1.8 GiB hoy) no es posible cifrar 5.1 GiB y que la herramienta no elude la física del disco.
  9. Los CA son medibles e incluyen 200 MiB y >1 GiB con hash idéntico y RSS reproducible, carpetas con videos grandes, rechazos adversariales, sin salida parcial, v1 legible, mensaje de espacio claro, fixtures de cinco tipos y sin secretos en logs; CA-V12-16 cubre >2 GiB y está PENDIENTE.
  10. El plan de pruebas incluye comandos reales no interactivos, fixtures definidas y evidencia exigida; **P-V12-REAL está marcado PENDIENTE** por falta de espacio y no se afirma ejecución.
  11. Cierra con decisiones pendientes numeradas (D-3..D-10) y propuesta de resolución para cada una, y con el anexo de resolución de los hallazgos BA y CTO.
  12. No se ha programado, instalado ni modificado código, actas, `DECISIONS.md` ni especificaciones previas; **la spec no autoriza implementación**.

---

## Decisiones pendientes (propuestas con recomendación)

[REQUISITO CONFIRMADO — D-1 y D-2 están **cerradas por el CO** en `DECISIONS.md:47` (punto 15) y **no se presentan como pendientes**; D-3..D-10 siguen abiertas. Ninguna se presenta como aprobada.]

1. ~~**D-1 — Extensión del archivo individual v2.**~~ **CERRADA por el CO** (`DECISIONS.md:47`, punto 15): `.bvault` para v2 individual, `.enc` reservado a v1. No se reescala. Implementación en Fase 3/4 (§10.4).
2. ~~**D-2 — Factor de espacio configurable.**~~ **CERRADA en producto por el CO** (`DECISIONS.md:47`, punto 15): default ≈2× + 64 MiB y variable de entorno opcional con mínimo 1.0. **Único residual: NS-2, a dictamen de Seguridad** (§8 RF-V12-13, §15.4). El nombre `BLACKVAULT_SPACE_FACTOR` y el mecanismo se congelan en Fase 3 sin reabrir la decisión.
3. **D-3 — Comportamiento de `[07]` (CTO/BA/Seguridad).** ¿Verificación completa obligatoria (propagando `KeyMaterial` desde la CLI, CTO-V12-3) o campos marcados «sin verificar»? **Recomendación: verificación completa**, para cumplir literalmente el requisito del CO.
4. **D-4 — Semántica de `entry_count` en `kind = 0x01` (CTO/Seguridad).** **Recomendación: `entry_count = 0`** (sin manifiesto); ya implementado en `streaming.py:89` y `format.py:204-205`; congelar en Fase 3 sin alterar `header_len = 78`. Congelación formal en NS-3.
5. **D-5 — Autorización de implementación (CO/PM).** Esta spec **no la concede**. **Recomendación: condicionarla** al dictamen de Seguridad (NS-1..NS-5, extensión a `[01]`/`[02]`) y al registro de D-3..D-10.
6. **D-6 — Espacio para la prueba real (CO/usuario).** El usuario debe liberar espacio suficiente para la carpeta `Photos-1-005`. **Recomendación: no ejecutar P-V12-REAL hasta que `df -h` acredite el mínimo exigido**; documentar el rechazo actual como evidencia, no como fallo de la herramienta.
7. **D-7 — Publicación en GitHub (CO).** Requiere autorización expresa adicional (v1.1-7). **Recomendación: mantenerla separada y no incluirla en esta autorización.**
8. **D-8 — Entrega multiplataforma (CO).** Validar Linux/Windows después de macOS. **Recomendación: mantener macOS primero** y reevaluar la limitación de permisos de Windows.
9. **D-9 — Cota de tamaño del pipeline (CTO-V12-1; Seguridad + PM Nivel 2).** `STREAM_MAX_FILE_SIZE = 2 GiB` hace fallar 5.1 GiB con `UnsupportedFormatError`. **Recomendación: elevar el default a 8 GiB** (configurable por `BLACKVAULT_STREAM_MAX_FILE_SIZE`) o eliminar la cota sujeta a espacio; justificación en §10.5. **Sujeta a dictamen de Seguridad (C-03/v1.1-8); NO aprobada.** Condiciona CA-V12-16, P-V12-15 y P-V12-REAL.
10. **D-10 — Sufijo de destino de `[02]` frente a `[11]` (CTO-V12-5; PM/CTO Nivel 2).** `paths.py` debe distinguir `.bvault` de `.enc` y usar un sufijo determinista propio para archivo v2, distinto de `_restored`. **Recomendación: `_file.dec` o equivalente**, registrado antes de Fase 3. No requiere volver al CO.

---

## Anexo de resolución de revisiones (v1.2-r2)

[REQUISITO CONFIRMADO] Resolución **documental** de los hallazgos devueltos por BA y CTO. **Ninguna fila autoriza implementación, modifica `DECISIONS.md`, cierra un dictamen de Seguridad ni declara tecnología verificada.**

### A.1 Hallazgos del Business Analyst (`V12-BA-REVIEW.md`)

| Hallazgo | Acción aplicada en esta reelaboración | Sección(es) |
|---|---|---|
| **BA-V12-01** (ALTO) — D-1/D-2 cerradas por el CO y tratadas como pendientes | D-1 y D-2 retiradas de «Decisiones pendientes» y rotuladas **DECISIÓN DEL CO REGISTRADA** con cita `DECISIONS.md:47` (punto 15); D-2 queda con el único residual NS-2 a Seguridad; D-3..D-8 se conservan como pendientes legítimas | Control y régimen; §2; §5.6/5.9/5.10; §8 RF-V12-07/13; §10.4; §15.4; §20; §22; Decisiones 1-2 |
| **BA-V12-02** (MEDIO) — `P-V12-REAL` no identifica la operación | `Photos-1-005` declarada **carpeta** procesada con **`[10]`/`[11]`**; `[01]`/`[02]` demostrados con fixtures individuales; objetivo y §19.3 separados | Control y régimen; §1; §2; §4; §6.1; §19.3; P-V12-REAL en §19.2/§19.4 |
| **BA-V12-03** (MEDIO) — RSS sin procedimiento reproducible | Entrypoint no interactivo `blackvault.bench`, hook `bv_v12_measure` inyectado en servicios (nunca en `core/`), comando real con `/usr/bin/time -l`; prohibido medir el menú interactivo | §9 RNF-V12-01/10; §13; §19.1 paso 2; CA-V12-02/08 |
| **BA-V12-04** (BAJO) — Fixtures ISO/ZIP/HEIC/MP4 sin definir | Cinco fixtures renombradas con comandos concretos, una >64 MiB; declaración explícita de **ausencia de sniffing** | §6.2; §18 CA-V12-03; §19.1 paso 1; P-V12-03 |
| **BA-V12-05** (BAJO) — Trazabilidad de §14.1 y matriz | Cuarta columna «Criterios / pruebas» restaurada en §14.1; `F-07` sustituido por CA-V12-05/CA-V12-15 (F-07 queda como hallazgo v1.1 cerrado, `V11-SEC-FINAL-CLOSURE.md:112`); `P-V12-REAL` incluido en §19.2 y §19.4 | §14.1 y su nota; §19.2; §19.4 |
| **BA-V12-06** (MEDIO) — Variable de entorno sin fijar | Nombre fijado **`BLACKVAULT_SPACE_FACTOR`** y mecanismo (variable de entorno leída en `config/settings.py`, default 2.0, mínimo 1.0, rechazo de <1.0) congelado en Fase 3 **sin reabrir D-2** | Control y régimen; §8 RF-V12-13; §14.1; §17; §18 CA-V12-10/11; §19.1 paso 3; §20 Fase 3 |

### A.2 Hallazgos y adaptaciones del CTO (`V12-CTO-ARCHITECTURE.md`)

| Hallazgo | Acción aplicada en esta reelaboración | Sección(es) |
|---|---|---|
| **CTO-V12-1** (BLOQUEANTE) — Techo de 2 GiB | Cota reconocida con citas `settings.py:38-40`, `streaming.py:98`, `format.py:200`; propuesta de ampliación a 8 GiB o eliminación sujeta a espacio, **no aprobada**, sometida a Seguridad/PM (D-9/NS-5); CA-V12-16 y P-V12-15 **PENDIENTES** por espacio y dictamen | Control y régimen; «Estado real verificado»; §2; §3; §8 RF-V12-17; §9 RNF-V12-09; §10.5; §14.1; §15.1/15.4; §16 R-11; §18 CA-V12-16; §19.1 paso 4; §19.2; §19.4; §20; D-9 |
| **CTO-V12-2** — `[06]` sin variante streaming | `[06]` usa `authenticate_stream_file` → `_authenticate_stream(..., sink=None)` y `verify_v2_stream`; sin segunda autenticidad, sin `require_approval()` | §7.3; §9 RNF-V12-08; §10.1; §13; §18 CA-V12-08 |
| **CTO-V12-3** — `[07]` no recibe clave | Limitación técnica explícita; verificación completa exige propagar `KeyMaterial` desde la CLI, o marcar «sin verificar»; elección diferida a D-3 | §7.3; §8 RF-V12-09; §10.2; §11 (D-3) |
| **CTO-V12-4** — Guarda duplicada y error mal clasificado | Extracción de `folder_service.py:55-66` a `files/space.py::ensure_free_space`, tres llamadores, antes del temporal; `OSError` también como `InsufficientSpaceError` | §7.4; §8 RF-V12-18; §10.1; §10.2; §13; §16 R-6 |
| **CTO-V12-5** — Colisión de sufijos `[02]`/`[11]` | `paths.py` debe distinguir `.bvault`/`.enc` y usar sufijo determinista propio para `[02]`, distinto de `_restored`; registrado como D-10 (Nivel 2) | §7.5; §8 RF-V12-19; §10.2; §16 R-12; D-10 |

### A.3 Estado final del anexo

- [REQUISITO CONFIRMADO] 6 hallazgos BA y 1 hallazgo CTO bloqueante (más 4 adaptaciones de contrato CTO) quedan **resueltos en el plano documental** en este mismo archivo, sin tocar actas ni decisiones.
- [REQUISITO CONFIRMADO] **Siguen bloqueantes y NO resueltos aquí:** el dictamen de Seguridad (NS-1..NS-5, extensión a `[01]`/`[02]`), la autorización operativa (D-5), la liberación de espacio (D-6/P-V12-REAL) y la autorización expresa de publicación (D-7).
- [REQUISITO CONFIRMADO] **Esta spec NO autoriza implementación.** Toda biblioteca sigue siendo **CANDIDATA A VERIFICAR EN FASE 2** y `P-V12-REAL` permanece **PENDIENTE** por falta de espacio físico.
