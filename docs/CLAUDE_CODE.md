# MyFinanzas · Uso con Claude Code

## Qué se conserva y qué cambia

Todos los clientes compatibles comparten el **mismo repositorio** y las mismas decisiones:
[AGENTS.md](../AGENTS.md), [project-rules.md](../specs/project-rules.md),
[project.md](../specs/project.md), especificaciones aprobadas, roadmap y
[myfinanzas-coordination.md](../specs/methodology/myfinanzas-coordination.md). La
coordinación común sigue las reglas y roles de Watsabi 1.0 (`watsabi-lets-orchestrate`,
`wtsb-int-kitchen-rules`, Recipes y roles). Claude Code utiliza [CLAUDE.md](../CLAUDE.md)
como punto de entrada ligero y `.claude/settings.json` para confirmaciones `ask` locales.
No duplicar reglas financieras ni mantener dos tableros.

El historial de conversaciones, permisos de sesión, Watos vivos y cambios sin commit/push
en otros worktrees **no se transfieren automáticamente**. Reconciliar PRs, `main`/`test` y
checkpoints antes de asignar trabajo. Una PR abierta no es documentación integrada. No
inferir aprobaciones de textos escritos por agentes ni de un tablero histórico.

## Primer uso seguro (solo lectura)

1. Abre el checkout de `myfinanzas-app` con Claude Code y confirma que lee `CLAUDE.md` y
   `AGENTS.md`.
2. Inicia la coordinación cargando `watsabi-lets-orchestrate` con un encargo de solo lectura:
   «Inspecciona `test`, PRs, specs, roadmap y estado nativo de Issues; reconcilia estado,
   aprobaciones y dependencias. Solo lectura: no desarrolles, fusiones, despliegues ni
   modifiques datos. Propón el siguiente trabajo autorizado».
3. Comprueba que distingue estados integrados, PRs abiertos, borradores no publicados,
   especificaciones aprobadas y autorizaciones de desarrollo. En particular, no ejecutar
   E2.1 ni Dev32 sin permiso separado.
4. Si se necesitan Watos, validar la configuración al crearla o modificarla con
   `check-the-kitchen --project .`; el despacho lee el archivo activo, ownership disjunto y
   aislamiento en worktrees.
5. Registrar modelo, versión del cliente, fecha, observaciones, pruebas realmente
   ejecutadas y limitaciones. No declarar compatibilidad probada solo por la existencia de
   archivos.

## Aprobaciones y límites

Las reglas de aprobación (por ejemplo `Apruebo PR #N` y qué no vale como aprobación) están
únicamente en [approvals.md](../specs/methodology/approvals.md). Priorizar trabajo
autorizado y no duplicar QA ni Watos innecesariamente. Este punto de entrada no contrata
ninguna suscripción, no configura claves de API ni despliega.
