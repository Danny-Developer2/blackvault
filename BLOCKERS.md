# BLACKVAULT — Bloqueos

## Bloqueos actuales
- Ninguno técnico en Fase 1.

## Bloqueos activos (Fase 4)
- Streaming bloqueado por el dictamen de Seguridad (APROBADO CON CONDICIONES, 12 hallazgos). No se implementa; 2 pruebas SKIP documentadas. No es un fallo del producto entregado: es una limitación declarada.
- Posible defecto de UX en la opción [00] Exit: RESUELTO POR QA como NO DEFECTO. `00` sale con «Sesión finalizada. BLACKVAULT.»; `0` no es opción válida y muestra error controlado con rc=0 (QA-REPORT OBS-01). No se requiere corrección.
- Sin bloqueos de infraestructura: Docker y subagents operativos.
- Puerta de gobernanza F1-05: APROBADA por el CO el 2026-11-27 («tienes la autorización para la realización de los puntos»). Ya no bloquea; sigue vigente la prohibición de commit/push/publicación sin autorización específica.

## Bloqueo técnico detectado (delegación de especialistas)
- `delegate_task` falló dos veces (deleg_4c45f99d, deleg_452f8a62), ambas con HTTP 404: "This model is no longer available". El modelo asignado a los subagents fue `meituan/longcat-2.5:free`, retirado del proveedor.
- `hermes fallback list`: no hay proveedores de respaldo configurados.
- `hermes status --full`: Nous Portal con sesión iniciada pero sin créditos pagados utilizables (afecta herramientas administradas; la inferencia gratuita de esta sesión funciona).
- Config local desalineada: `hermes status` reporta `stepfun/step-3.7-flash:free`, distinto del modelo activo de la sesión (`tencent/hy4-flash:free`).
- Docker no está en ejecución (socket ausente). No es causa del fallo: la delegación corre en la nube.
- `docs/spec/BLACKVAULT-SPEC.md` SÍ existe y está verificado: 475 líneas, 22 secciones ordenadas, anexo H-01..H-13 y C1..C5. El bloqueo original quedó resuelto; el estado actual se refleja en PROJECT_STATUS.md.
- Se pusieron en manos del CO cuatro alternativas (recargar créditos, configurar fallback, autorizar Gemini, o que el orquestador asuma el rol de Spec Writer). El CO eligió arreglar primero los subagents.

## RESUELTO (2026-11-27)
- Docker Desktop iniciado (v29.9.2) y servicios del departamento levantados: `ollama`, `brain-service`, `n8n` (health 200 en 11434, 8001, 5678).
- `hermes config set delegation.backends.model_map.options.0.model tencent/hy4-flash:free` (antes `meituan/longcat-2.5:free`, retirado → HTTP 404).
- Prueba mínima de delegación: subagent devolvió `{"status":"OK"}` con `tencent/hy4-flash:free`. Enrutamiento funcional.
- Riesgo abierto: los tres servicios publican en 0.0.0.0; pendiente de decisión del CO sobre limitarlos a 127.0.0.1.
