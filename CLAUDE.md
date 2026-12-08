@AGENTS.md

# MyFinanzas · Punto de entrada de Claude Code

Punto de entrada ligero para Claude Code bajo Watsabi 1.0. Las decisiones financieras,
arquitectura, roadmap, permisos y estado del proyecto viven en el repositorio; la
coordinación común sigue las reglas y roles de Watsabi.

- Lee al inicio `AGENTS.md`, `specs/project-rules.md`,
  `specs/methodology/myfinanzas-coordination.md` y el estado nativo de las Issues en
  GitHub (Project #4 es histórico).
- Las reglas de aprobación viven en `specs/methodology/approvals.md` y
  `specs/project-rules.md`. `.claude/settings.json` solo añade confirmaciones `ask` locales;
  no concede ni sustituye aprobaciones.
- En MyFinanzas la aprobación de especificación **no** autoriza desarrollo y el permiso de
  push **no** autoriza merge.
- No reactives Dev32/PR30, VPS, despliegues ni datos financieros reales sin autorización
  específica.

Para puesta en marcha segura: [guía de Claude Code](docs/CLAUDE_CODE.md).
