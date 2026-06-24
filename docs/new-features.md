# Pending features / Funcionalidad pendiente

**ES** | [English](#english)

Lista de capacidades **fuera del alcance** de v1/v2 inicial, con motivación y dependencias estimadas. Cada ítem es independiente salvo donde se indique.

---

## Tests automatizados (pytest)

**Motivación:** regresión al refactorizar reescritura SQLite y validaciones.

**Alcance:** fixtures **sintéticos** (rutas, `rewrite_paths`, reglas de aborto). Sin copias reales de `state.vscdb` en el repo.

**Dependencias:** `pytest` (solo desarrollo).

**CI opcional:** matriz Python 3.10–3.12 en GitHub Actions.

---

## VS Code / Copilot (v2)

**Motivación:** piloto `Planificacion_2.0` usa Copilot además de Cursor.

**Alcance:** `workspaceStorage`, `chatSessions/*.jsonl`, claves en `state.vscdb` (`chat.ChatSessionStore.index`, etc.).

**Dependencias:** stdlib (`sqlite3`).

**Doc:** `docs/how-vscode-copilot-stores-chats.md`.

---

## Multi-root `.code-workspace`

**Motivación:** `workspace.json` con `"workspace":` en lugar de `"folder":`.

**Alcance:** detección, aborto en v1; soporte completo pendiente.

**Ejemplo local:** `spec-kit/spec-kit.code-workspace`.

---

## Workspaces hijo dentro del origen

**Motivación:** mover `D:\Proyectos` con hijos registrados en `workspaceStorage` es distinto a mover un hijo aislado.

**Alcance:** v1 aborta si hay hashes cuya ruta es subcarpeta estricta de `--source`.

---

## VS Code Insiders

**Motivación:** datos en `%APPDATA%\Code - Insiders\User\`.

**Dependencias:** detección de rutas de perfil.

---

## Perfiles / `--user-data-dir` personalizado

**Motivación:** instalaciones no estándar de Cursor o Code.

---

## Modo copiar + migrar chats (`--migrate-only`)

**Motivación:** carpeta destino ya existe (copia manual); solo reenganchar storage.

**Distinto de:** move estricto (destino no debe existir).

---

## Duplicar chats (origen y destino con el mismo historial)

**Motivación:** dos carpetas activas con las mismas conversaciones.

**Enfoque:** duplicación SQLite o [cursaves](https://github.com/Callum-Ward/cursaves) (solo Cursor).

---

## macOS / Linux

**Motivación:** portabilidad futura.

**Alcance:** `paths.py` multiplataforma; rutas `~/Library/...`, `~/.config/...`.

**Dependencias sugeridas:** `psutil` (detección de procesos).

**Referencia:** [cursaves `paths.py`](https://github.com/Callum-Ward/cursaves) (macOS/Linux; sin Windows).

---

## PyInstaller / ejecutable sin Python

**Motivación:** máquinas sin Python instalado.

---

## Integración con cursaves

**Motivación:** flujo documentado “export en origen / import en destino” como alternativa al move in-place.

**Nota:** cursaves no cubre VS Code.

---

## `move-workspace list`

**Motivación:** evolución de `listar-chats.ps1` leyendo `workspace.json` en lugar de grep en `state.vscdb`.

---

## Remote SSH / WSL

**Motivación:** URIs `vscode-remote://` en `workspace.json` y checkpoints.

**Alcance:** fuera de v1 Windows local.

---

## English

Same items as above: automated tests (out of scope for now), VS Code v2, multi-root workspaces, child workspaces, Insiders, custom profiles, migrate-only mode, chat duplication, macOS/Linux (`psutil`), PyInstaller, cursaves integration, `list` subcommand, remote SSH/WSL.

See `README.md` for v1/v2 milestones.
