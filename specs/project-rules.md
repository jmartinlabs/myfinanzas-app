# MyFinanzas · Reglas del proyecto

Reglas locales de MyFinanzas App, independientes del cliente o proveedor. Se aplican sobre
las reglas comunes de Watsabi (`wtsb-int-kitchen-rules`, Recipes y roles); ante cualquier
conflicto prevalece la regla más estricta.

## 1. Revisión independiente y contratos críticos
- Antes de entregar una especificación o cualquier contrato financiero, de integridad
  histórica, migración o frontera de arquitectura/seguridad, realiza una
  revisión técnica independiente (rol `review` o `advisor` según corresponda).
- Las decisiones financieras y funcionales viven únicamente en su spec propietaria
  (`specs/NN-*`); no se reabren, duplican ni infieren.
- Aprobar una spec **no** autoriza desarrollo: el paso a desarrollo exige autorización de
  alcance explícita y separada.

## 2. Recipes y gates locales
- Ninguna Recipe de Watsabi rebaja los gates de MyFinanzas: si un cambio acotado toca
  semántica financiera, integridad histórica, migraciones o seguridad, escala de inmediato
  al Recipe y revisión correspondientes.
- Para cualquier entrega funcional o técnica:
  - Separa explícitamente los contratos futuros pendientes de los criterios del incremento vigente.
  - Respeta los límites de fixtures ficticios/demo; nunca uses datos financieros reales sin
    autorización específica.
  - No incluyas credenciales, secretos ni rutas personales en código, logs ni evidencias.
  - Verifica contraste y accesibilidad en cambios de UI.
  - Respeta los límites de reintentos ante fallos; no ocultes errores ni desactives checks.
  - Toda evidencia de CI debe quedar ligada al SHA exacto verificado.
  - Distingue siempre entre **implementado**, **aprobado** e **integrado** (`main`/`test`);
    nunca avances el roadmap ni el estado de épicas por implicación.

## 3. Disciplina de QA y evidencia
- Toda evidencia reutilizada debe declararse como tal; cualquier comprobación no ejecutada se
  informa explícitamente como `UNRUN` (nunca como pasada ni reejecutada implícitamente).
- El QA independiente se ejecuta siempre en un Wato limpio de solo lectura (rol `qa`), nunca
  confundido con la revisión interna del coordinador ni con la verificación del autor (`developer`).

## 4. Configuración de despacho
- El modelo del coordinador lo configura el propietario en su cliente y no se cambia automáticamente.
- La configuración versionada vive exclusivamente en `.agents/harnesses/t3.json`; si existe `.agents/harnesses/t3.local.json`, lo sustituye en exclusiva y no se mezclan.
- Si el proveedor o modelo resuelto no está disponible, el despacho se detiene sin sustituirlo ni activar pago o créditos; cualquier sustitución exige autorización expresa.
- El uso de perfiles `complex`, `advisor` o `council` requiere autorización expresa por uso;
  no se invocan automáticamente.

## 5. Infraestructura, datos reales y límites
- Nunca reactives Dev32/PR30, infraestructura VPS en pausa ni despliegues sin autorización
  específica.
- Nunca accedas, importes ni publiques datos financieros reales, bases de datos reales,
  credenciales ni secretos.

## 6. Cierre, pausa y merge
- En cierres o pausas de sesión prevalece `wtsb-int-sayonara-baby` para consolidar trabajo
  recuperable sin cruzar gates ni dejar trabajadores descontrolados.
- El permiso de push/PR **no** autoriza merge: todo merge exige aprobación explícita del
  propietario (la regla más estricta prevalece; nunca activar `auto-merge`).
- La promoción `test → main` exige aprobación independiente y nunca se infiere del merge a `test`.
