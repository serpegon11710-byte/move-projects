# move-workspace

**ES** | [English](#english)

Herramienta para **mover una carpeta de workspace** y **re-vincular el historial de chats** del IDE en la nueva ruta. El path original queda libre para un proyecto nuevo **sin chats**.

Casos de uso principal:

- Rehacer un proyecto desde cero y conservar el anterior (con chats) en otra ruta, p. ej. `Planificacion_2.0` → `Planificacion_2.0_old`.
- Mover un workspace a otro disco o carpeta manteniendo conversaciones de Cursor (v1) y VS Code (v2).

**No** duplica chats en dos carpetas a la vez. Para backup/sync de chats **solo Cursor** sin mover el repo, usa [cursaves](https://github.com/Callum-Ward/cursaves) (no incluye VS Code).

## Estado del proyecto

| Versión | Alcance |
|---------|---------|
| **v0.1 (actual)** | Esqueleto: CLI, validaciones, `--dry-run`, estructura de backup/rollback |
| **v1** | Move + Cursor (`workspaceStorage`, `globalStorage`, transcripts) |
| **v2** | VS Code / Copilot + piloto `Planificacion_2.0` |

## Requisitos

- Windows 10+
- Python **3.10+** (recomendado 3.11 o 3.12)
- Cursor estable (v1); Visual Studio Code estable (v2)

## Instalación

```powershell
cd C:\path\to\move-projects
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
```

## Uso

**Cierra Cursor y VS Code** antes de cualquier operación real.

### Python

```powershell
python -m move_workspace --dry-run --source "C:\path\to\project" --dest "C:\path\to\backup\project_old"
python -m move_workspace --source "C:\path\to\project" --dest "C:\path\to\backup\project_old"
```

Rutas **relativas** se resuelven respecto al directorio de trabajo actual (`pwd`), no respecto al script.

### PowerShell (cwd = carpeta del tool)

```powershell
.\move-workspace.ps1 --dry-run --source ".\mi-proyecto" --dest "C:\path\to\backup\mi-proyecto_old"
```

### Doble clic (.bat)

`move-workspace.bat` invoca el `.ps1`. Sin argumentos no realiza un move; abre una consola — usa la terminal con argumentos.

### Parámetros

| Parámetro | Descripción |
|-----------|-------------|
| `--source` | Carpeta origen (existente) |
| `--dest` | Carpeta destino (**no** debe existir) |
| `--create-parent` | Crear el padre de `--dest` si no existe |
| `--dry-run` | Validar e informar sin cambios |
| `--rollback` | Restaurar backup y revertir move |
| `--backup TIMESTAMP` | Backup concreto para rollback (default: el más reciente) |

## Seguridad

1. Ejecuta siempre **`--dry-run`** primero.
2. Se crea backup en `backups/<nombre-origen>/<timestamp>/` (no se sube a git).
3. Si algo falla: **`--rollback`** con el mismo `--source` y `--dest`.
4. Detalle técnico: `docs/how-cursor-stores-chats.md`, `docs/how-vscode-copilot-stores-chats.md`.

## Documentación

- `docs/how-cursor-stores-chats.md` — formato de almacenamiento Cursor (v1)
- `docs/how-vscode-copilot-stores-chats.md` — Copilot en VS Code (v2)
- `docs/new-features.md` — funcionalidad pendiente
- `listar-chats.ps1` — utilidad auxiliar para localizar hashes de workspace

## Licencia

MIT

---

## English

Tool to **move a workspace folder** and **re-link IDE chat history** to the new path. The original path is left free for a **clean** new project without chats.

Main use case: rebuild a project from scratch while keeping the old tree (with chats) elsewhere, e.g. `Planificacion_2.0` → `Planificacion_2.0_old`.

**Does not** duplicate chats across two folders. For **Cursor-only** chat backup/sync without moving the repo, use [cursaves](https://github.com/Callum-Ward/cursaves) — it does **not** support VS Code.

### Project status

| Version | Scope |
|---------|--------|
| **v0.1 (current)** | Skeleton: CLI, validation, `--dry-run`, backup/rollback layout |
| **v1** | Move + Cursor storage |
| **v2** | VS Code / Copilot |

### Requirements

- Windows 10+
- Python **3.10+**
- Stable Cursor (v1); stable VS Code (v2)

### Install

```powershell
cd C:\path\to\move-projects
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
```

### Usage

Close **Cursor and VS Code** before real runs.

```powershell
python -m move_workspace --dry-run --source "C:\path\to\project" --dest "C:\path\to\backup\project_old"
```

Relative paths resolve against the **current working directory**. The `.ps1` launcher sets cwd to the tool directory.

### Safety

Always `--dry-run` first; backups under `backups/`; `--rollback` with the same `--source` / `--dest` if needed.

See `docs/` for storage format details and `docs/new-features.md` for out-of-scope items (tests, macOS/Linux, Insiders, multi-root, etc.).
