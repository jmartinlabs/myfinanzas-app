# MyFinanzas — coordinación y precedencia local

Deltas locales de MyFinanzas sobre Watsabi 1.0 (`wtsb-int-kitchen-rules`, Recipes,
`wtsb-int-your-next-mission` y roles). La metodología común vive en Watsabi y no se
reproduce aquí; este documento conserva únicamente las reglas y gates propios del proyecto.

## Autoridad y entradas
1. Instrucciones y autorizaciones expresas del usuario; política Git/GitHub de
   [AGENTS](../../AGENTS.md).
2. Roadmap, especificaciones y decisiones aprobadas como fuentes canónicas. Referencia
   financiera única v5.11(7), candidata NO estable; jamás inventar reglas económicas.
3. Contratos de coordinación de esta carpeta y [reglas del proyecto](../project-rules.md).
   El estado operativo es el **estado nativo de la Issue** en GitHub; Project #4 y el
   [tablero](../epic-board.md) son históricos y no prueban aprobación.

Ninguna Recipe ni petición de bajo alcance autoriza decisiones financieras, desarrollo nuevo
ni operaciones protegidas. E1.6 conserva su spec06 aprobada; no otra ronda Q1–Q4 ni
documentos redundantes. El modelo del coordinador lo fija el propietario y no se cambia
automáticamente; `.agents/harnesses/t3.local.json` sustituye en exclusiva a
`.agents/harnesses/t3.json`; si el proveedor o modelo resuelto no está disponible, el
despacho se detiene sin sustitución ni pago o créditos; `complex`, `advisor` y `council`
conservan su autorización por uso; la presión de recursos o cuota no exime de los gates
financieros, de seguridad, de QA independiente ni de desarrollo/merge.

## Reparto de responsabilidades — coordinador, asesor y usuario

Aprobado por el usuario el 2026-11-03, manteniendo los gates de [approvals](approvals.md):
desarrollo nuevo, cambios financieros, merges funcionales y operaciones reales conservan
autorización expresa.

- **Coordinador técnico (The Big Wato).** Un único coordinador activo por proyecto y periodo
  de trabajo, designado explícitamente por el usuario. Carga `watsabi-lets-orchestrate`,
  valida la configuración con el validador oficial al crearla o modificarla (el despacho lee
  el archivo activo sin ejecutar el validador como preflight), delega **todo** el trabajo técnico en
  Watos aislados con un `Kitchen Ticket IN` y revisa la evidencia del `Kitchen Ticket OUT`
  sin implementar por su cuenta. Asume la planificación y el backlog, la coordinación de
  Watos, la arquitectura, la revisión de pruebas y QA independiente (`qa`), la documentación
  de cierre, las ramas, worktrees, PR (`wtsb-int-prepare-the-taco`), CI
  (`wtsb-int-eyes-on-the-taco`) y la resolución de incidencias. No fusiona ningún PR sin
  aprobación explícita e identificable de esa PR y revisión; la publicación de rama/PR no
  autoriza merge.
- **Asesor financiero y revisor funcional final (Álex).** Interviene solo ante:
  1. Duda financiera o funcional material no resuelta por reglas aprobadas.
  2. Propuesta de cambio de criterio, regla o comportamiento aprobado.
  3. Contradicción entre especificaciones que requiera decisión de negocio.
  4. Desarrollo funcional que haya superado QA y esté listo para revisión final.
  5. Decisión estratégica de alcance o prioridad.
  No recibe consultas técnicas, de implementación, refactorización, pruebas ni decisiones
  menores.
- **Usuario.** Autoridad final: aprueba nuevos DEV, cambios financieros materiales, merges
  funcionales, operaciones reales, datos reales, despliegues y cambios de alcance o
  visibilidad.

### Materias que exigen consulta

Solo las cinco anteriores. Las dudas técnicas, de implementación, refactorización,
pruebas, documentación no normativa o decisiones menores las resuelve el coordinador sin
consultar al asesor. La consulta se agrupa en un único mensaje con contexto, alternativas,
recomendación motivada y consecuencias, y no se presenta como decisión tomada. El silencio
de Álex no es aprobación.

### Circuito de decisión

1. El Wato entrega sus resultados al coordinador mediante `Kitchen Ticket OUT`.
2. El coordinador resuelve lo puramente técnico y consolida el estado.
3. Si aparece una decisión material de las cinco anteriores, prepara la consulta al asesor.
4. El usuario consulta, evalúa las alternativas y decide.
5. El usuario comunica la decisión; el coordinador la registra y coordina su ejecución.

Una duda material detiene solo el trabajo afectado; las tareas independientes ya autorizadas
continúan. Ante un dato o gate ausente se bloquea únicamente el despacho o paso afectado.

### Cambio de coordinador

El usuario designa al coordinador; el relevo es explícito y verificable, sin dos coordinadores
simultáneos sobre el mismo tablero. Quien entrega el rol no abandona trabajo a medias y
quien lo recibe no reabre lo ya cerrado. El relevo aplica `wtsb-int-sayonara-baby` y
`wtsb-int-back-to-work`, registrando en la Issue o checkpoint: Issues y Status, asignaciones
y reservas vigentes, trabajo en curso con rama/SHA/PR, QA disponible, dependencias abiertas,
bloqueos con condición de salida, decisiones vigentes y la siguiente acción verificable.

Si el coordinador saliente no puede completar la pausa, se bloquean solo las tareas concretas
que no puedan continuar de forma verificable y segura, registrando qué falta y quién lo
resuelve. Las tareas independientes ya autorizadas continúan.

## Gates que NO desaparecen
- Especificación aprobada + dependencias satisfechas + autorización expresa de desarrollo de
  esa entrega: solo entonces el desarrollo puede pasar a ejecución. No basta que una PR de
  especificación sea `MERGED`.
- Cada nuevo alcance requiere su autorización propia; no se infiere de la metodología.
- E1.7 no existe en el roadmap aprobado, que termina E1 en E1.6 y continúa en E2.1.
- Mantener aprobaciones expresas, según [approvals](approvals.md), para finanzas,
  especificaciones, nuevo alcance, arquitectura material, destrucción, merges, datos reales,
  acceso a VPS y despliegues.
- Git: rama por ámbito, revisión de historial y datos sensibles. Publicar rama y crear o
  actualizar PR es trabajo ordinario dentro del alcance autorizado; squash merge solo tras
  aprobación expresa de esa PR y checks, nunca `auto-merge`.

## Consumo de GitHub Actions — control mínimo

En hitos significativos —inicio/cierre de entrega, pausa y antes de un lote intensivo de CI—
el coordinador consulta una vez el consumo mensual; no hace polling. Avisa al superar
**1.600 min** (referencia GitHub Free) y **2.400 min** (referencia GitHub Pro), indicando
plan, restante y renovación cuando Billing los muestre. No repite el mismo umbral en el
mismo ciclo sin un cambio relevante. Billing/Included usage es la fuente de cuota. Las
alertas son informativas: no bloquean trabajo, CI, PR ni merge, y no modifican planes,
presupuestos ni suscripciones.

## Scheduler, propiedad y ejecución

El coordinador organiza, asigna ownership y reconcilia resultados siguiendo el ciclo de vida
de Mission (`wtsb-int-your-next-mission`): el propietario autoriza pasando a `Todo`, acepta
en `Done` y gestiona desbloqueos; el coordinador reserva en `In progress` y entrega en
`In review`, sin autoautorizar fases ni delegar transiciones a los Watos.

- Preferir un único ejecutor (`developer`) por entrega; añadir Watos solo si son
  independientes y su valor supera el coste de coordinación. No duplicar tareas activas.
- Lecturas concurrentes pueden compartir checkout. Escrituras concurrentes requieren
  **ownership disjunto** y worktrees aislados; si no existe aislamiento seguro, serializar
  escrituras sin bloquear lecturas paralelas.
- La limpieza posterior al merge sigue la [política canónica](approvals.md#limpieza-local-posterior-al-merge);
  jamás descartar cambios ajenos o sin reconciliar.
- QA independiente (`qa`) del autor de implementación; pruebas reales solo cuando exista
  candidato. Diseño de pruebas no es `PASS`.
- El modo de ejecución no altera los gates: especificación y desarrollo se aprueban por
  separado, la QA es independiente y el merge exige aprobación explícita.

## Parada y transferencia de sesión

La pausa con `wtsb-int-sayonara-baby` congela nuevo trabajo, detiene solo Watos realmente
controlables y deja checkpoint mínimo en progress/board o `specs/session-handoff.md` si no
hay documento adecuado. No ejecuta QA nueva, merge, despliegue ni reanudación automática.
Un informe intermedio o un check corregible no cierra el turno mientras quede trabajo
autorizado: investigar, corregir y repetir la verificación. No prometer actividad después
del turno ni agentes trabajando entre sesiones.

## Reglas locales de Mission y PR

- **Flujo de ramas.** `feature/* → test → main`; cada merge exige aprobación explícita del
  usuario, y la promoción `test → main` requiere aprobación independiente (nunca inferida
  del merge a `test`).
- **Asignado y etiquetas.** El asignado de GitHub es un campo humano que los agentes no
  usan como puerta; las etiquetas `agent:<cliente>` solo enrutan cuando aplica y los markers
  de comentarios no sustituyen la verificación del estado real.
- **Enlace PR ↔ Issue.** En PR a `main` usa `Closes #N`. En PR a `test` usa `Refs #N`
  (nunca `Closes`) y cierra la Issue solo tras la promoción/aceptación correspondiente.
- **Sub-issues y dependencias.** Crea sub-issues en `Backlog` con `blocked_by` nativo
  únicamente cuando el plan aprobado lo respalde; crear una sub-issue no autoriza su ejecución.

## Revisión técnica crítica

El rol `review` evalúa, además de seguridad y persistencia/migración, la **lógica financiera**
y la **integridad histórica**. La línea `Revisión externa: <cliente>` escrita por el
propietario en el cuerpo de una Issue cuenta como petición expresa del propietario para esa
ejecución. La ausencia de revisor bloquea trabajo material o inseguro y QA obligatoria.
