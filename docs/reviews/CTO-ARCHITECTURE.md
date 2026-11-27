# BLACKVAULT — Revisión de arquitectura (CTO / Software Architect)

Estado: Fase 1, revisión preliminar. Solo lectura y propuesta: no se programó, no se instalaron dependencias, no se crearon entornos virtuales, no se ejecutaron pruebas y no se modificaron `BRIEF.md` ni `BLACKVAULT-SPEC.md`.

Alcance de la evidencia de esta revisión:

- [OBSERVADO] Se leyeron íntegramente `docs/spec/BRIEF.md` (94 líneas) y `docs/spec/BLACKVAULT-SPEC.md` (380 líneas). El directorio `docs/` contiene únicamente `spec/` con esos dos archivos; `docs/reviews/` no existía antes de este documento.
- [OBSERVADO] No se ha ejecutado ninguna verificación de bibliotecas, por lo que ninguna tecnología se declara verificada en este documento.
- [REQUISITO CONFIRMADO, citado pero no reverificado aquí] BRIEF §15 y SPEC §§7-9 afirman que no hay código previo ni dependencias instaladas. Esta revisión no inspeccionó el resto del árbol del proyecto, por lo que esa afirmación se hereda de la spec, no se reproduce como hallazgo propio.

Convenciones: `[PROPUESTA]` = sujeta a validación del PM y aprobación del CO; `[CANDIDATA A VERIFICAR]` = requiere venv + instalación de versión fijada + prueba mínima real + registro de versión y salida en Fase 2 (SPEC §11 y §20); `[SUPUESTO]` = juicio técnico no confirmado; `[OBSERVADO]` = leído o listado en esta revisión.

**Todo el contenido técnico siguiente es PROPUESTA SUJETA A VALIDACIÓN DEL PM Y APROBACIÓN DEL CO. Ninguna tecnología se declara verificada. La puerta F1-05 de aprobación explícita del CO previa a escribir código permanece vigente (BRIEF §11 y §72; SPEC §20).**

---

## 1. Veredicto técnico

**VIABLE CON CONDICIONES.**

Argumentos a favor:

- [REQUISITO CONFIRMADO] El alcance es acotado y coherente: un producto CLI local, sin servicios externos, sin GUI y sin algoritmos propios (BRIEF §§1-2 y §5; SPEC §§1, 6.2 y 13). No hay dependencia de infraestructura de red que bloquee el diseño (SPEC §13).
- [REQUISITO CONFIRMADO] Los requisitos criptográficos se apoyan en primitivas estándar: AES-256-GCM, nonce aleatorio por operación, RNG del SO, validación de autenticidad antes de entregar salida, versionado del formato (BRIEF §5; RF-01, RF-02, RF-03, RF-11, RF-12, RF-19; SPEC §15.3). La separación de capas exigida (BRIEF §9; SPEC §10.1) es realizable con cualquier lenguaje con ecosistema cripto maduro.
- [REQUISITO CONFIRMADO] Las 10 opciones del menú y las 13 pruebas están definidas y son trazables a criterios de aceptación (BRIEF §§4 y 13; SPEC §§7, 18 y 19), lo que permite diseñar la arquitectura sin inventar funcionalidad.
- [OBSERVADO] La spec ya identifica los puntos abiertos como decisiones pendientes en lugar de ocultarlos (SPEC cierre, decisiones 1-7), lo que facilita una propuesta condicionada y honesta.

Condiciones que deben resolverse antes de declarar viabilidad plena (ninguna está resuelta en esta revisión):

- **C1 — Verificación real de tecnologías (Fase 2).** Toda biblioteca candidata debe pasar por venv, instalación de versión fijada, prueba mínima ejecutada y registro de versión y salida; sin esa evidencia permanece como CANDIDATA A VERIFICAR (SPEC §11, §17 y §19; BRIEF §11 relativo a no afirmar pruebas sin evidencia).
- **C2 — Formato autenticado para archivos grandes.** BRIEF §10 y RF-23 exigen un formato definido y sometido a revisión criptográfica; SPEC §12 y decisión 5 lo dejan pendiente. Sin esa definición no puede implementarse el procesamiento por bloques (ver §6 de este documento).
- **C3 — Decisión sobre Argon2id en v1.** RF-18 y la decisión 3 del SPEC condicionan la derivación desde contraseña a habilitación por el CO. La propuesta recomendada es no habilitarla en v1 para reducir superficie, pero la decisión es del CO.
- **C4 — Alcance multiplataforma y empaquetado.** BRIEF §1 y RNF-7 exigen macOS/Linux/Windows "mientras las dependencias lo permitan"; la decisión 2 del SPEC aún no fija si la primera entrega es multiplataforma. El empaquetado es candidato a verificar (SPEC §11).
- **C5 — Puerta de gobernanza.** Ninguna implementación puede iniciarse antes de F1-05 (BRIEF §11 y §72; SPEC §20 y §22). Esta revisión no la considera satisfecha.

[SUPUESTO] Complejidad global media-alta, coherente con la estimación preliminar del SPEC §21: la incertidumbre se concentra en el formato streaming, la verificación de dependencias y las pruebas multiplataforma.

---

## 2. Arquitectura propuesta (capas y responsabilidades)

[PROPUESTA] Arquitectura modular en capas con un núcleo criptográfico aislado y una fachada de servicios entre la CLI y el dominio, extendiendo la separación mínima obligatoria de BRIEF §9 y SPEC §10.1.

| Capa | Responsabilidad | Restricción de dependencias |
|---|---|---|
| `cli/` | Presentación exclusiva: banner ASCII, menú 00-09, captura de entradas, validaciones de interfaz, progreso, mensajes de éxito/advertencia/error y render de results (BRIEF §3-4; RF-21, RF-22). Cada opción es un módulo propio con validaciones (BRIEF §4). | Puede depender solo de `services/` y de `errors/`, `logging/`, `config/`. **No importa librerías criptográficas ni módulos de `core/`**. |
| `services/` | Orquestación de casos de uso: cifrar, descifrar, verificar, generar/importar/exportar clave y consultar información. Traduce peticiones de la CLI a operaciones del núcleo y aplica las reglas de flujo de BRIEF §6-7. | Depende de `core/`, `keys/`, `files/`, `integrity/`, `config/`, `errors/`, `logging/`. No depende de `cli/`. |
| `core/` | Único lugar autorizado para primitivas criptográficas: AES-256-GCM, generación de nonce, KDF opcional y (si se aprueba) streaming AEAD. Interfaz estable y auditable (SPEC §10.1). | Módulo puro: no depende de `cli/`, `keys/`, `files/` ni de la terminal. Solo RNG del SO y biblioteca verificada (SPEC §13). |
| `keys/` | Generación de clave de 256 bits, identificador único, metadatos (fecha, algoritmo, versión), codificación Base64, importación validada, exportación/respaldo y permisos restrictivos (RF-03 a RF-06, RF-14 a RF-17). | Usa `core/` para RNG; usa `files/` para escritura segura. Nunca expone material de clave a `logging/`. |
| `files/` | Validación de existencia/accesibilidad de rutas (RF-07), preservación del original (RF-09), control de sobrescritura (RF-10), escritura en temporal + renombrado atómico (RNF-05, RNF-06) y lectura/escritura por flujo para archivos grandes (RF-23). | No implementa criptografía; recibe bytes o manejadores de `core/`/`services/`. |
| `integrity/` | Parseo y validación de cabecera versionada, verificación de etiqueta de autenticidad y de commit final, y operación independiente de verificación (RF-11, RF-13, RF-19). | Usa `core/` para verificar etiquetas; no entrega contenido a la CLI, solo resultado de verificación. |
| `config/` | Opción 09: ubicación del almacén de claves, modalidad de derivación (si se habilita) y umbrales de streaming. Valores por defecto sujetos a decisiones 3 y 6 del SPEC. | No guarda secretos (RNF-02). |
| `errors/` | Excepciones tipadas y traducción a mensajes claros sin detalles criptográficos explotables (RNF-13). Diferencia success/warning/error (RF-22). | Transversal: importada por todas las capas; no importa ninguna. |
| `logging/` | Logger seguro con lista de campos prohibidos (clave, contraseña, material secreto, nonce crudo si se decide) y filtro de redacción (SPEC §10.1, RNF-02). | Transversal; no importa ninguna capa de negocio. |
| `tests/` | Unitarias (núcleo, formato, errores), integración (flujos completos) y aceptación (13 casos con evidencia, SPEC §19). | Prueban `services/` y `core/` sin depender de la terminal; las de aceptación ejercitan la CLI. |
| `docs/` | `spec/` como fuente autoritativa, `reviews/`, `plan/` y README de ejecución desde entorno limpio (RNF-10; SPEC §10.2 y §22). | No contiene secretos ni evidencias con claves reales. |

Flujo de dependencias propuesto (las flechas indican "depende de"):

```
  cli/ (menu + commands 00-09)
        |
        v
  services/  (orquestación de casos de uso)
        |       |        |        |
        v       v        v        v
     keys/   files/  integrity/  config/
        |       |        |
        +-------+--------+
                v
              core/  (AES-GCM, nonce, KDF opcional, streaming pendiente de revisión)

  errors/  y  logging/  <- transversales, importados por todas las capas
```

Regla de dependencias unidireccional (SPEC §10.1): la CLI depende de servicios; el núcleo no depende de la CLI. `core/` no conoce formatos de archivo ni rutas; `files/` no conoce claves; `integrity/` no decide políticas de salida; `services/` es el único orquestador.

**Regla dura: la CLI nunca implementa operaciones criptográficas** (BRIEF §9; SPEC §10.1). Consecuencias propuestas:

- Los módulos de `cli/commands/` son adaptadores delgados: recogen datos, validan formato de entrada y llaman a un servicio; no contienen primitivas, claves ni etiquetas GCM.
- La comprobación de esta regla se instrumenta como prueba estática: ningún archivo bajo `cli/` puede importar la biblioteca criptográfica ni `core/`; se registra el resultado como evidencia (SPEC §19, "sin registro no se considera aprobado").
- Las excepciones criptográficas se traducen en `errors/` a mensajes de operación ("clave incorrecta o archivo manipulado") sin distinción explotable (SPEC §15.1).

---

## 3. Estructura de directorios propuesta

[PROPUESTA] Árbol alineado con las diez opciones del menú (BRIEF §4; RF-21) y con la separación mínima obligatoria (BRIEF §9). Sustituye la estructura preliminar del SPEC §10.2, que queda como antecedente.

```
BlackVault/
├── README.md                         # ejecución desde entorno limpio (RNF-10)
├── DECISIONS.md                      # registro único de decisiones Nivel 1 y 2
├── PROJECT_STATUS.md
├── BLOCKERS.md
├── TASK_BOARD.md
├── pyproject.toml                    # propuesto; versiones fijadas SOLO tras verificación Fase 2
├── docs/
│   ├── spec/
│   │   ├── BRIEF.md
│   │   └── BLACKVAULT-SPEC.md
│   ├── reviews/
│   │   ├── BA-REVIEW.md
│   │   ├── CTO-ARCHITECTURE.md       # este documento
│   │   └── SECURITY-REVIEW.md        # sugerido para la revisión criptográfica (BRIEF §10)
│   └── plan/
│       └── PM-EXECUTION-PLAN.md
├── src/
│   └── blackvault/
│       ├── __init__.py
│       ├── __main__.py               # punto de entrada
│       ├── cli/
│       │   ├── menu.py               # bucle principal y despacho 00-09
│       │   ├── banner.py             # banner ASCII y panel de versión/estado (BRIEF §3)
│       │   ├── prompts.py            # entradas, confirmación de sobrescritura
│       │   ├── renderer.py           # colores, progreso, separadores, degradación ANSI
│       │   └── commands/
│       │       ├── encrypt.py        # [01] Encrypt File
│       │       ├── decrypt.py        # [02] Decrypt File
│       │       ├── generate_key.py   # [03] Generate Encryption Key
│       │       ├── import_key.py     # [04] Import Encryption Key
│       │       ├── export_key.py     # [05] Export / Backup Key
│       │       ├── verify.py         # [06] Verify Encrypted File
│       │       ├── file_info.py      # [07] File Information
│       │       ├── key_info.py       # [08] Key Information
│       │       ├── settings.py       # [09] Security Configuration
│       │       └── exit.py           # [00] Exit (salida ordenada)
│       ├── services/
│       │   ├── encryption_service.py
│       │   ├── decryption_service.py
│       │   ├── verification_service.py
│       │   ├── key_service.py
│       │   └── info_service.py
│       ├── core/
│       │   ├── aead.py               # AES-256-GCM; único punto de contacto con la librería
│       │   ├── nonce.py              # nonce aleatorio por operación (RF-02)
│       │   ├── kdf.py                # Argon2id opcional; NO habilitado en v1 (decisión 3)
│       │   └── streaming.py          # BLOQUEADO hasta revisión criptográfica (BRIEF §10)
│       ├── keys/
│       │   ├── key.py                # clave de 256 bits + metadatos (RF-14)
│       │   ├── codec.py              # Base64 estricto para respaldo (RF-04, RF-15)
│       │   ├── store.py              # almacén local; ubicación pendiente (decisión 6)
│       │   └── permissions.py        # 0600 en Unix / ACL en Windows (RF-16)
│       ├── files/
│       │   ├── paths.py              # validación de ruta y canonicalización (RF-07)
│       │   ├── safe_write.py         # temporal + renombrado atómico (RNF-05, RNF-06)
│       │   └── io_stream.py          # lectura/escritura por bloques (RF-23)
│       ├── integrity/
│       │   ├── format.py             # magic, versión, cabecera y AAD (RF-19, SPEC §12)
│       │   └── verifier.py           # verificación independiente (RF-13)
│       ├── config/
│       │   └── settings.py           # opción 09; sin secretos (RNF-02)
│       ├── errors/
│       │   └── exceptions.py         # errores tipados y mensajes seguros (RNF-13)
│       └── logging/
│           └── secure_logger.py      # redacción de secretos (SPEC §10.1, RNF-02)
├── tests/
│   ├── unit/                         # core, formato, errores, permisos
│   ├── integration/                  # flujos cifrar/descifrar/verificar
│   ├── acceptance/                   # los 13 casos del BRIEF §13
│   ├── fixtures/                     # datos de prueba sintéticos, SIN claves reales
│   └── evidence/                     # salidas, comandos, versiones y SO por caso
└── (futuro) scripts/, .github/       # solo si el CO autoriza CI/publicación
```

[SUPUESTO] Se propone `src/blackvault/` como paquete importable para permitir pruebas unitarias sin terminal (SPEC §13). La herramienta de empaquetado multiplataforma se decide en Fase 2 (SPEC §11, decisión 2); hasta entonces el árbol no fija formato de distribución.

---

## 4. Selección justificada de bibliotecas

[OBSERVADO] No se ha creado ningún venv, instalado ningún paquete ni ejecutado ninguna prueba en esta revisión. **Todas las entradas de esta sección son CANDIDATA A VERIFICAR.** Criterio único de aceptación, común a todas (SPEC §11 y §185): (1) crear entorno virtual; (2) fijar versión concreta en el archivo de dependencias; (3) instalar esa versión; (4) ejecutar una prueba mínima real; (5) registrar versión instalada, comando, salida y SO. Sin esos cinco pasos, ninguna se declara verificada.

| Tecnología | Estado | Criterio concreto de verificación en Fase 2 | Justificación de la candidatura / por qué no las alternativas |
|---|---|---|---|
| Python 3 (runtime) | CANDIDATA A VERIFICAR | Crear venv; registrar `python3 --version` real; ejecutar script mínimo de ida y vuelta cifrado/descifrado; registrar salida y SO. | [RECOMENDACIÓN] Portabilidad macOS/Linux/Windows y ecosistema cripto maduro (SPEC §180). [SUPUESTO] Alternativas como Go o Rust supondrían cambiar el lenguaje propuesto en la spec y añadir complejidad de empaquetado; no se descartan por defecto, pero requerirían cambio de alcance y reevaluación del CTO/PM. |
| `cryptography` — `AESGCM` | CANDIDATA A VERIFICAR (primera opción propuesta) | Fijar versión; instalar en venv; ejecutar AES-256-GCM ida y vuelta con clave de 32 bytes y nonce aleatorio de 96 bits; forzar fallo de autenticación con un bit modificado y comprobar rechazo; registrar versión y ambas salidas. | [RECOMENDACIÓN] Cubre RF-01/RF-02/RF-11/RF-12 con una API de AEAD que gestiona la etiqueta, y es la primera opción propuesta en la decisión 4 del SPEC. [SUPUESTO] Su backend mantenido y uso extendido reducen riesgo de implementación propia (RNF-01); la disponibilidad de Argon2id en la versión fijada debe confirmarse en Fase 2, no asumirse. |
| `PyNaCl` | CANDIDATA A VERIFICAR (alternativa) | Fijar versión; instalar en el mismo venv; ejecutar la misma prueba mínima de cifrado autenticado; registrar versión y salida. Comprobar explícitamente si expone AES-GCM. | [SUPUESTO, a confirmar en Fase 2] PyNaCl se asocia a secretbox/AEAD ChaCha20-Poly1305, no a AES-GCM; si la versión verificada no expone AES-256-GCM, quedaría descartada por incumplir BRIEF §5 y RF-01. No se afirma esto como verificado: la comparación se resuelve con evidencia de Fase 2 (decisión 4 del SPEC). |
| Argon2id (`argon2-cffi` o KDF de `cryptography`) | CANDIDATA A VERIFICAR; **condicionada** a decisión 3 del CO | Confirmar la API real en la versión fijada; ejecutar derivación mínima con parámetros explícitos (t_cost, m_cost, paralelismo, salt aleatorio) y registrarlos junto con la salida. | Cumple la alternativa robusta prevista en BRIEF §5 y RF-18. [RECOMENDACIÓN] Preferir la implementación ya incluida en la biblioteca criptográfica elegida si la versión verificada la contiene, para no añadir una dependencia más; `argon2-cffi` como alternativa. [SUPUESTO] PBKDF2 se descarta como sustituto silencioso: la spec exige Argon2id o alternativa aprobada por arquitectura, lo que requeriría aprobación explícita. Solo se habilita si el CO aprueba su inclusión en v1. |
| `Rich` (presentación) | CANDIDATA A VERIFICAR | Fijar versión; instalar en venv; renderizar banner ASCII, mensaje de advertencia, barra de progreso y salida sin ANSI; registrar versión y salida observable. | Cubre banner, colores semánticos, progreso y separadores exigidos en BRIEF §3 y SPEC §14. [SUPUESTO] Alternativas descartadas por juicio técnico: `click`/`typer` introducen un framework de comandos que no encaja con el menú numerado obligatorio (BRIEF §4, RF-21) y amplían superficie; `colorama` resuelve color en Windows pero no progreso ni banner; ANSI manual es frágil en Windows, por lo que la degradación graceful (SPEC §14) debe verificarse de todos modos. |
| `pytest` (pruebas) | CANDIDATA A VERIFICAR | Fijar versión; instalar en venv; ejecutar una prueba mínima real; registrar versión, comando y salida. | [RECOMENDACIÓN] Permite separar unitarias/integración/aceptación (SPEC §19) y producir evidencia reproducible. Alternativa `unittest` (stdlib) no se descarta, pero no aporta el mismo soporte de fixtures y parametrización para los 13 casos; la elección final se registra tras verificación. |
| Empaquetado (PyInstaller / equivalente) | CANDIDATA A VERIFICAR; **condicionada** a decisión 2 | Construir ejecutable mínimo en cada SO objetivo; ejecutarlo desde entorno limpio siguiendo el README; registrar versión de la herramienta, SO y salida. | SPEC §11 y RNF-7. [SUPUESTO] No se fija herramienta ni plataformas de la primera entrega: depende de la decisión CO sobre alcance multiplataforma. |

Nota de gobernanza (BRIEF §11 y §64; SPEC §11 y §186): prohibidas instalaciones globales; cualquier instalación futura ocurre en entorno virtual y tras autorización. Esta revisión no realizó ninguna.

---

## 5. Modelo de amenazas (STRIDE aplicado al BRIEF)

[PROPUESTA] Mapeo STRIDE de las diez amenazas reconocidas por el CO (BRIEF §10; SPEC §15.1), con controles derivados de requisitos confirmados. Los controles son propuestos y requieren validación de Seguridad.

| # | Amenaza del BRIEF §10 | STRIDE | Control propuesto | Respaldo en spec |
|---|---|---|---|---|
| 1 | Archivos manipulados | Tampering | Verificar etiqueta GCM antes de entregar cualquier contenido; incluir la cabecera como AAD para detectar manipulación de versión/nonce/ID; rechazo sin salida parcial. | BRIEF §5 y §10; RF-11, RF-12, RF-19; SPEC §12 y §15.1 |
| 2 | Clave incorrecta | Spoofing / Tampering (fallo de autenticación) | Tratar el fallo como error genérico de "clave incorrecta o archivo manipulado", sin mensajes que distingan causa ni filtren información; no crear archivo de salida. | BRIEF §5; RF-12; SPEC §15.1, RNF-13 |
| 3 | Archivos truncados | Tampering | Comprobar longitud esperada y commit final autenticado; rechazo del archivo incompleto. | BRIEF §10; RF-12; SPEC §15.1 |
| 4 | Rutas inválidas | DoS / Tampering (path traversal) | Validar existencia y accesibilidad antes de operar (RF-07); canonicalizar y rechazar rutas fuera del directorio autorizado; mensajes claros sin traza explotable. | BRIEF §10 y §11; RF-07; RNF-04, RNF-13 |
| 5 | Archivos de gran tamaño | DoS | Procesamiento por flujo con tamaño de bloque y límite total definidos; formato autenticado revisado; sin liberar salida hasta verificación completa. | BRIEF §10; RF-23; RNF-12; SPEC §12 |
| 6 | Interrupciones durante el cifrado | DoS / Repudiation de la operación | Escribir siempre en archivo temporal del mismo directorio; promover a nombre final solo tras completar y validar; limpiar temporales huérfanos. | BRIEF §10; RNF-05, RNF-06; SPEC §10.1 y §15.1 |
| 7 | Colisiones de nombres | Tampering / DoS | Comprobar existencia del destino; nombres temporales con identificador único; autorización explícita antes de cualquier reemplazo. | BRIEF §10; RF-10 |
| 8 | Sobrescritura accidental | Tampering | No eliminar ni modificar el original (RF-09); rechazar destino existente salvo confirmación explícita (RF-10); renombrado atómico como última etapa. | BRIEF §6 y §10; RF-09, RF-10; CA-06 |
| 9 | Exposición de claves | Information Disclosure | Permisos 0600/ACL restringida; sin claves ni contraseñas en logs, reportes, configuración ni pantalla salvo el respaldo Base64 deliberado con advertencia; sin transmisión externa. | BRIEF §5, §8 y §10; RF-04, RF-16, RF-17; RNF-02, RNF-03 |
| 10 | Archivos de salida incompletos | Tampering / DoS | Verificación final antes del renombrado atómico; si falla la autenticación, cancelar sin entregar salida. | BRIEF §7, §10; RF-11, RF-12; RNF-05, RNF-06 |

Amenazas adicionales a considerar, ya señaladas en SPEC §15.1:

| Amenaza adicional | STRIDE | Control propuesto |
|---|---|---|
| Reutilización de nonce | Tampering / Information Disclosure | Nonce aleatorio nuevo en cada operación (RF-02); en streaming, esquema de unicidad estricta pendiente de revisión criptográfica (ver §6); nunca derivar nonce del ID de clave. |
| Manipulación de la cabecera de versión | Tampering | Cabecera autenticada como AAD; rechazo de versión desconocida sin degradación silenciosa (RF-19; SPEC §12). |
| Compartir clave sin canal seguro | Information Disclosure | Advertencia en exportación; el producto no transmite claves (RNF-03); política de respaldo manual bajo responsabilidad del usuario (decisión 6). |
| Ejecución desde directorios no autorizados | Elevation of Privilege / Tampering | Restricción de rutas al directorio autorizado del proyecto (BRIEF §11 y §63); validación en `files/paths.py` y en config. |

[SUPUESTO] No se propone control de acceso por usuarios ni auditoría de encryptación multi-usuario: están fuera de alcance (SPEC §6.2). Todo control debe ser verificado por Seguridad antes de considerarse suficiente; esta revisión no sustituye esa aprobación.

---

## 6. Formato de archivo cifrado propuesto (versionado)

[PROPUESTA SUJETA A REVISIÓN CRIPTOGRÁFICA] Diseño preliminar que desarrolla SPEC §12 y RF-19. **Nada de lo aquí descrito está implementado ni validado.**

Principios:

- Formato autocontenido y versionado: la cabecera permite a las opciones 06 y 07 informar sin descifrar contenido (RF-13, RF-20).
- Toda la cabecera se autentica como AAD, de modo que cambiar versión, nonce o ID de clave provoque fallo de autenticación (SPEC §12: "debe validarse contra manipulación de cabecera").
- El ID de clave viaja en la cabecera para la asociación clave-archivo (RF-06); **la clave nunca viaja en el archivo cifrado**.
- Versión desconocida → error explícito; sin "downgrade" automático.

Cabecera propuesta (v1, longitudes y orden a confirmar en revisión):

| Campo | Longitud propuesta | Finalidad |
|---|---|---|
| Magic bytes | 8 bytes ASCII, p. ej. `BLACKVLT` | Identificar el formato antes de parsear (RF-19). |
| Versión de formato | 2 bytes, big-endian | Versionado (RF-19). |
| Flags | 1 byte | Modalidad: clave directa vs derivación por contraseña (RF-18, decisión 3). |
| Suite KDF / parámetros | 1 byte + bloque opcional | Identificar Argon2id y sus parámetros si se habilita; ausente en v1 propuesta. |
| ID de clave | 16 bytes aleatorios | Asociación clave-archivo (RF-06, RF-14). |
| Nonce base | 12 bytes | Nonce de 96 bits para el modo de archivo único; base de la derivación en streaming (sujeto a revisión). |
| Longitud de cabecera | 4 bytes | Extensibilidad futura sin romper versiones anteriores. |
| Longitud total del plaintext | 8 bytes | Detección de truncado al cotejar con el commit final. |

Cuerpo y cierre propuestos:

- Modo archivo único (por debajo de un umbral de tamaño a definir con datos reales, RNF-12): una sola operación AES-256-GCM con nonce aleatorio de 96 bits y etiqueta de 16 bytes. Verificación de la etiqueta antes de escribir la salida definitiva (RF-11, RF-12).
- Modo archivos grandes (RF-23, BRIEF §10): **diseño pendiente y bloqueado**. Esquema candidato a estudiar: chunks con nonce derivado de un nonce base mediante un contador estrictamente monótono, etiqueta GCM por chunk, número de secuencia y longitud autenticados, y un commit final autenticado que vincule cabecera + número de chunks + longitud total. Solo después de verificar todos los tags y el commit se promueve el archivo temporal a salida final.

**Advertencia criptográfica explícita (BRIEF §10; RF-23; SPEC §12, §16 y decisión 5):** no improvisar AES-GCM por bloques. [SUPUESTO / juicio técnico a confirmar por Seguridad] Reutilizar la misma pareja clave-nonce en bloques independientes destruye la seguridad de GCM: permite reutilización de flujo de clave y puede facilitar ataques a la autenticación. Concatenar etiquetas por bloque sin autenticar el número, el orden y el total de bloques no detecta reordenamiento ni truncado del último bloque. Un esquema de contador debe garantizar unicidad absoluta del nonce incluso tras reanudación o interrupción. Por tanto:

- Queda **prohibido** implementar cualquiera de estos esquemas sin revisión criptográfica previa del CTO y Seguridad.
- La revisión debe decidir: construcción exacta, límite de tamaño de chunk y de archivo, manejo de reanudación, política de salida (buffered a temporal vs streaming con retención), y si se adopta una construcción estándar publicada en lugar de un diseño propio.
- Hasta entonces, `core/streaming.py` existe solo como espacio reservado en la estructura de directorios, no como funcionalidad.

---

## 7. Estrategia de gestión de claves

[PROPUESTA] Desarrolla BRIEF §8, RF-03 a RF-06 y RF-14 a RF-17, y SPEC §15.2.

Generación:

- Clave simétrica de 256 bits (32 bytes) obtenida del generador seguro del SO (BRIEF §5; RF-03; SPEC §13).
- Sin claves derivadas de contraseña en v1: la modalidad Argon2id queda deshabilitada salvo decisión CO (BRIEF §5; RF-18; decisión 3).
- Identificador único aleatorio de 16 bytes por clave (RF-06, RF-14), distinto del material de clave y presente en la cabecera del archivo cifrado.
- Metadatos obligatorios: ID, fecha de creación (UTC), algoritmo y versión (RF-14), y flags de modalidad.

Almacenamiento y permisos:

- Archivo de clave independiente, dentro de un almacén local cuya ubicación por defecto está pendiente de decisión (decisión 6 del SPEC).
- Permisos restrictivos: `0600` en Unix; en Windows, ACL que conceda acceso solo al usuario actual y al sistema. [SUPUESTO] El mecanismo concreto de Windows debe verificarse en Fase 2 en el SO real; no se afirma aquí.
- Creación con permisos restrictivos desde el primer momento, evitando una ventana en la que el archivo sea legible por otros; la comprobación de permisos se incluye en las pruebas unitarias.
- Sin claves, contraseñas ni secretos en logs, reportes ni configuración (RNF-02; SPEC §15.3); el almacén no se publica en GitHub (BRIEF §11).

Exportación / respaldo:

- Codificación Base64 de la clave para respaldo manual (RF-04), idealmente dentro de un sobre (envelope) con versión, ID, fecha, algoritmo y material codificado, para que la importación pueda validar coherencia. Formato exacto a fijar tras aprobación.
- La exportación muestra la clave en pantalla solo con advertencia previa: puede exponerla a personas con acceso a la terminal o a su historial (BRIEF §8; RF-17).
- El producto no transmite claves a servicios externos (RNF-03); sin copias automáticas en la nube (decisión 6).

Importación:

- Validación estricta del formato: decodificación Base64 sin tolerancia a caracteres extraños, longitud exacta de 32 bytes, versión soportada y metadatos coherentes (RF-15).
- Política de ID duplicado a definir: rechazo o sustitución solo con confirmación explícita (RF-10 por analogía).
- Si no hay respaldo, advertencia clara de que el contenido no podrá recuperarse (RF-05; BRIEF §5 y §8).

Asociación y recuperación:

- El ID de clave en la cabecera permite seleccionar la clave correcta para descifrar/verificar (RF-06) sin revelar la clave.
- Si falla la autenticación con la clave seleccionada, el error es genérico (clave incorrecta o archivo manipulado), sin indicar cuál de las dos causas ocurrió (SPEC §15.1).

---

## 8. Riesgos técnicos y decisiones que requieren CO/PM

[PROPUESTA] Riesgos adicionales a los ya listados en SPEC §16:

| Riesgo | Impacto | Mitigación propuesta / estado |
|---|---|---|
| Formato streaming mal diseñado | Pérdida de confidencialidad/integridad en archivos grandes | Bloqueo de `core/streaming.py` hasta revisión criptográfica (C2, §6). |
| Biblioteca no verificada o cambiada entre entornos | Resultados no reproducibles, falsa afirmación de viabilidad | Verificación Fase 2 con versión fijada y evidencia (C1). |
| Reutilización de nonce / manipulación de cabecera | Compromiso criptográfico | Nonce aleatorio por operación y cabecera como AAD (§5 y §6); a validar por Seguridad. |
| Exposición de clave en historia de terminal o logs | Compromiso de todos los archivos asociados | Advertencia, permisos, redacción en logger, sin secretos en config (§7); prueba 12. |
| Multiplataforma no verificada | Fallo de empaquetado o de permisos en Windows/Linux | Limitar primera entrega según decisión 2; verificar en SO real (C4). |
| Dependencia de la puerta F1-05 interpretada como bloqueo técnico | Confusión de gobernanza | `BLOCKERS.md` distingue puerta de aprobación de bloqueo real (SPEC §16 y §20). |

Decisiones que requieren pronunciamiento del CO (retomadas de SPEC cierre, sin resolverse):

1. Ruta definitiva del proyecto: propuesta recomendada `/Users/ing_juan/Desktop/BlackVault` (ya es el directorio de trabajo de Fase 1).
2. Alcance multiplataforma de la primera entrega: propuesta recomendada entregar primero macOS con núcleo portable y verificar Linux/Windows después.
3. Argon2id en v1: propuesta recomendada **no habilitarla** en v1; mantener como modalidad opcional planeada.
4. Biblioteca definitiva: propuesta recomendada verificar `cryptography` (AESGCM) frente a `PyNaCl` con venv, prueba mínima y versión real; adoptar la que pase con evidencia.
5. Formato autenticado para archivos grandes: propuesta recomendada aprobar un esquema de chunks autenticados con nonce de unicidad estricta y commit final, **solo tras revisión del CTO y Seguridad**; no improvisar AES-GCM por bloques.
6. Política de respaldo de claves: propuesta recomendada almacén local con permisos restrictivos, respaldo manual Base64 bajo responsabilidad del usuario, sin nube.
7. Puertos Docker de servicios del departamento (n8n 5678, brain 8001, ollama 11434): propuesta recomendada limitarlos a `127.0.0.1` en lugar de `0.0.0.0`. [OBSERVADO] Es un riesgo de infraestructura de soporte citado en SPEC §16 y decisión 7; no forma parte del producto BLACKVAULT (SPEC §13).

Decisiones que requieren PM (Nivel 2, con revisión del CTO, registradas en `DECISIONS.md` sin volver al CO salvo cambio de alcance):

- Plan de verificación de Fase 2: orden, entorno y registro de evidencia de cada candidata (SPEC §11).
- Umbral de tamaño que separa modo archivo único de streaming, con datos de rendimiento reales (RNF-12) — no fijar cifras sin medición.
- Herramienta de empaquetado y matriz de SO de la primera entrega (decisión 2).
- Formato exacto del sobre de clave y política de IDs duplicados (§7).

---

## 9. Notas al plan de pruebas (13 casos, sin inventar evidencia)

[OBSERVADO] No se ejecutó ninguna prueba en esta revisión. Lo siguiente son instrucciones de instrumentación del plan del SPEC §19; no se afirma que ningún caso pase.

Regla común (BRIEF §11 y §69; SPEC §19 y §22): cada caso debe registrar **comando ejecutado, entrada, salida observada (stdout/stderr), código de salida, SO y versión real de las dependencias**, con fecha y ruta del artefacto de evidencia en `tests/evidence/<SO>/<caso>/`. Sin ese registro, el caso no se considera aprobado. Los datos de prueba son sintéticos; nunca se usa una clave real como evidencia publicable.

| # | Caso (BRIEF §13) | Instrumentación propuesta | Criterio de evidencia |
|---|---|---|---|
| 1 | Cifrado correcto | Cifrar fixture sintético; comprobar existence y formato Cabecera v1. | `.enc` generado, cabecera parseable, comando y salida registrados. |
| 2 | Descifrado correcto | Descifrar con clave correcta en directorio temporal. | Archivo recuperado escrito; salida registrada. |
| 3 | Hash original vs recuperado | Calcular hash del original y del recuperado en la misma ejecución. | Ambos hashes y comparación registrados (CA-03). |
| 4 | Rechazo de clave incorrecta | Descifrar con clave sintética distinta. | Error genérico; **no existe archivo de salida**; código de salida registrado. |
| 5 | Detección de manipulación | Modificar un byte del cuerpo y otro de la cabecera en copias separadas. | Ambos rechazos; sin salida; evidencia de qué byte se cambió. |
| 6 | Detección de truncado | Recortar el `.enc` en distintas posiciones, incluido el último bloque. | Rechazo en todos los casos; sin salida parcial. |
| 7 | Rutas inexistentes | Ruta de entrada inexistente y ruta de salida no escribible. | Error controlado, sin traza inesperada, sin archivo creado. |
| 8 | Archivos vacíos | Cifrar/descifrar fixture de 0 bytes con comportamiento documentado. | Comportamiento definido por escrito y salida registrada. |
| 9 | Archivos grandes | Usar fixture sintético por encima del umbral definido por PM. | Procesamiento con formato autenticado aprobado; sin salida hasta verificación completa (RF-23). **Bloqueado por C2.** |
| 10 | Protección ante sobrescrituras | Destino existente; intentar con y sin confirmación explícita. | Sin confirmación: rechazo y original intacto; con confirmación: comportamiento autorizado registrado. |
| 11 | Interrupciones | Interrumpir el cifrado en varios puntos; inspeccionar temporales y destino. | Ningún archivo temporal promovido a salida válida; limpieza documentada (RNF-06). |
| 12 | No exposición de claves en logs | Usar clave canario sintética; buscar su material en logs, reportes y configuración. | Búsqueda sin coincidencias; comando de búsqueda y salida registrados. |
| 13 | SO soportados | Ejecutar la batería en cada SO incluido en la decisión 2. | Evidencia por SO con versión real. Si un SO no está disponible, declarar limitación; **no afirmar cobertura**. |

Requisitos previos a la batería (SPEC §19 y §315): completar la verificación de tecnologías de Fase 2 (C1) y cerrar las decisiones CO 2, 3, 4 y 5 (C2, C3, C4). Niveles propuestos: unitarias para `core/`, `keys/`, `integrity/`, `errors/`; integración para flujos `services/`; aceptación para los 13 casos a través de la CLI. La prueba estática de que `cli/` no importa cripto (§2) se registra como evidencia adicional.

---

Cierre: este documento es una propuesta de arquitectura en revisión. No autoriza implementación, no declara tecnología verificada y no sustituye la aprobación explícita del CO (F1-05). Toda decisión aquí recomendada debe registrarse en `DECISIONS.md` cuando sea aprobada.
