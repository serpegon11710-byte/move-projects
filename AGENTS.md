# move-workspace — AGENTS.md

Normas para agentes que trabajan en este repositorio.

## Alcance

- **v1:** mover carpeta + re-vincular chats **Cursor** (Windows, instalación estable).
- **v2:** añadir **VS Code / Copilot**; piloto `Planificacion_2.0` → `Planificacion_2.0_old`.
- Fuera de alcance: ver `docs/new-features.md`.

## Seguridad de datos

- Siempre implementar / respetar `--dry-run`, backup en `backups/`, y `--rollback`.
- **Nunca** versionar `backups/` ni `exclude/`.
- Cursor y VS Code deben estar **cerrados** (bloqueo estricto).

## Referencias

- Almacenamiento Cursor: `docs/how-cursor-stores-chats.md` (basado en [cursaves](https://github.com/Callum-Ward/cursaves)).
- Almacenamiento VS Code: `docs/how-vscode-copilot-stores-chats.md` (v2).

## Shell (PowerShell 5.x)

Heredado del workspace padre `D:\Proyectos`:

- Encadenar con `;`, no `&&`.
- Texto multilínea para commits/PR: fichero UTF-8 + `git commit -F`, no heredoc Bash.
- Cuidado con `` ` `` y `<` en cadenas PowerShell.

## Fechas «de hoy» en documentación

Antes de escribir una fecha actual en docs, ejecutar `Get-Date -Format "yyyy-MM-dd"` y usar solo esa salida.
