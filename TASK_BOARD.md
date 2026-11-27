# BLACKVAULT — Tablero de tareas

| ID | Responsable | Objetivo | Estado | Dependencias | Entregable |
|----|-------------|----------|--------|--------------|------------|
| F1-01 | Spec Writer | Especificación de 22 secciones | terminado_verificado | F1-02, F1-03 | docs/spec/BLACKVAULT-SPEC.md (475 líneas, versión reelaborada) |
| F1-02 | Business Analyst | Validación de requisitos y criterios de aceptación | terminado_revision | F1-01 | docs/reviews/BA-REVIEW.md (REQUIERE AJUSTES, 13 hallazgos) |
| F1-03 | CTO / Software Architect | Arquitectura, directorios, bibliotecas, modelo de amenazas, gestión de claves | terminado_revision | F1-01 | docs/reviews/CTO-ARCHITECTURE.md (VIABLE CON CONDICIONES) |
| F1-04 | Project Manager | Plan, fases, riesgos y estimación | terminado_verificado | F1-02, F1-03 | docs/plan/PM-EXECUTION-PLAN.md (306 líneas) |
| F1-05 | CO | Aprobación explícita previa a código | terminado_aprobado | F1-01..F1-04 | Aprobación del CO en sesión 2026-11-27 |
| F2-01 | Senior Backend Engineer | Verificación real de bibliotecas en venv y cierre entregable 4 | terminado_verificado | F1-05 | docs/evidence/F2-VERIFICATION.md (cryptography 46.0.7 seleccionada) |
| F2-02 | CTO / Software Architect | Diseño del formato autenticado para archivos grandes | terminado_verificado | F1-05 | docs/design/F2-STREAMING-FORMAT.md |
| F2-03 | Cybersecurity Engineer | Dictamen de seguridad del formato | terminado_verificado | F2-02 | docs/reviews/SEC-FORMAT-REVIEW.md (APROBADO CON CONDICIONES; streaming bloqueado) |
| F3-01 | Senior Backend Engineer | Implementación del núcleo y CLI (sin streaming) | terminado_verificado | F2-01 | src/blackvault/ + docs/evidence/F3-TESTS.md (pytest final: 53 passed, 2 skipped) |
| F4-01 | QA Engineer | Auditoría independiente de las 13 pruebas | terminado_verificado | F3-01 | docs/reviews/QA-REPORT.md (27 PASS, 0 FAIL, 2 SKIP, 1 BLOQUEADO; APROBADO CON CONDICIONES) |
| F4-02 | Independent Code Reviewer | Revisión inicial de código (ciclo 0) | cerrado_corregido | F3-01 | docs/reviews/CODE-REVIEW.md (RECHAZADO, 17 hallazgos; todos corregidos en F4-04 y confirmados en F4-05) |
| F4-03 | Cybersecurity Engineer | Auditoría de seguridad del código implementado | cerrado_corregido | F3-01, F2-03 | docs/reviews/SEC-CODE-REVIEW.md (APROBADO CON CONDICIONES; S-01/S-02 cerrados en F4-07) |
| F4-04 | Senior Backend Engineer | Ciclo 1 de corrección de hallazgos | terminado_verificado | F4-02 | 17 hallazgos corregidos; pytest 49 passed, 2 skipped |
| F4-05 | Independent Code Reviewer | Re-revisión tras ciclo 1 | terminado_revision | F4-04 | docs/reviews/CODE-REVIEW-CYCLE1.md (APROBADO CON CONDICIONES; 6 hallazgos documentales) |
| F4-06 | Senior Backend Engineer | Ciclo 2 (S-01, S-02 y R-05) | terminado_verificado | F4-03, F4-05 | S-01 y S-02 cerrados y confirmados por Seguridad; pytest 53 passed, 2 skipped |
| F4-07 | Cybersecurity Engineer | Verificación de cierre S-01/S-02 | terminado_verificado | F4-06 | docs/reviews/SEC-CYCLE2-VERIFY.md (sin hallazgos bloqueantes) |
| F6-01 | Project Control & Reporting Analyst | Verificación final independiente | terminado_verificado | F4-07, F5-01 | docs/reports/PROJECT-CONTROL-VERIFICATION.md (12 entregables verificados; 9 inconsistencias documentales corregidas) |
| F5-01 | Technical Writer | README, manuales y changelog | terminado_verificado | F3-01 | README.md + 5 docs en docs/ + CHANGELOG.md |
| V11-01 | Spec Writer | Spec v1.1 (22 secciones) | terminado_verificado | decision CO 9-11 | docs/spec/BLACKVAULT-V1.1-SPEC.md (604+ lineas, fijaciones de Seguridad) |
| V11-02 | Business Analyst | Revision spec v1.1 | terminado_revision | V11-01 | docs/reviews/V11-BA-REVIEW.md (10 hallazgos resueltos) |
| V11-03 | CTO | Arquitectura v1.1 | terminado_revision | V11-01 | docs/reviews/V11-CTO-ARCHITECTURE.md (VIABLE CON CONDICIONES, CTO-1..5 resueltos) |
| V11-04 | Cybersecurity Engineer | Dictamen de diseno v1.1 | terminado_revision | V11-01 | docs/reviews/V11-SEC-DESIGN-DECISION.md (IMPLEMENTACION APROBADA CON CONDICIONES) |
| V11-05 | Senior Backend Engineer | Implementacion streaming y .bvault | terminado_revision | V11-04 | 108 passed, 2 skipped; barrera sigue False |
| V11-06 | QA Engineer | Auditoria QA v1.1 | terminado_revision | V11-05 | docs/reviews/V11-QA-REPORT.md (32 PASS, 1 FAIL: RSS) |
| V11-07 | Independent Code Reviewer | Revision de codigo v1.1 | terminado_revision | V11-05 | docs/reviews/V11-CODE-REVIEW.md (7 hallazgos, 2 ALTO) |
| V11-08 | Senior Backend Engineer | Ciclo 1 de correccion v1.1 | terminado_verificado | V11-06, V11-07 | H-1..H-7 y QA-01/03/04 corregidos; 113 passed |
| V11-09 | Cybersecurity Engineer | Cierre final de condiciones | terminado_verificado | V11-08 | docs/reviews/V11-SEC-FINAL-CLOSURE.md (activacion autorizada) |
| V11-10 | Orquestador | Activacion y cifrado real de fotos | terminado_verificado | V11-09 | STREAMING_APPROVED=True; 115 passed; docs/evidence/V11-REAL-FOLDER.md |
| V12-01 | Spec Writer / BA / CTO / Seguridad | Incremento v1.2 (spec, revisiones, dictamen) | terminado_verificado | decision CO 14-17 | docs/spec/BLACKVAULT-V1.2-SPEC.md y actas V12 |
| V12-02 | Senior Backend Engineer | Implementacion v1.2 y ciclo de correccion | terminado_verificado | V12-01 | 151 passed, 0 skipped; cota 8 GiB; guarda compartida |
| V12-03 | QA + Code Reviewer | Auditoria v1.2 y re-verificacion | terminado_verificado | V12-02 | docs/reviews/V12-QA-REPORT.md, V12-CODE-REVIEW.md y V12-CODE-REVERIFY.md (APROBADO) |
| V12-04 | Orquestador | P-V12-REAL (fotos de 5.1 GiB) | pendiente_datos | V12-03 | La ruta <HOME>/Downloads/Photos/Photos-1-005 ya no existe |
| V12-05 | Orquestador | Publicación v1.1/v1.2 en GitHub | terminado_verificado | autorización CO | commit 0ba047c en main; 0 secretos reales; 135 archivos remotos limpios |

Nota: ninguna tarea de implementación puede iniciarse hasta F1-05.
