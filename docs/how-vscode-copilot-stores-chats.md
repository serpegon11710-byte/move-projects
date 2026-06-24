# How VS Code / Copilot Stores Chat Data

**Status:** v2 — skeleton to be completed during implementation.  
**Validated for:** Windows, Visual Studio Code **stable** (`%APPDATA%\Code\User\`).  
**Not covered by:** [cursaves](https://github.com/Callum-Ward/cursaves) (Cursor only).

## Overview (expected layout)

```
%APPDATA%\Code\User\
├── globalStorage\
│   └── state.vscdb
└── workspaceStorage\
    └── <opaque-hash>\
        ├── workspace.json
        ├── state.vscdb
        └── chatSessions\
            └── *.jsonl
```

## Sidebar index

**Workspace DB:** `workspaceStorage/{hash}/state.vscdb`

**Key (expected):** `chat.ChatSessionStore.index` in `ItemTable` — list of Copilot chat sessions for that workspace.

> Confirm key names and schema on the target machine during v2 (VS Code updates may change storage).

## Session content

**Path:** `workspaceStorage/{hash}/chatSessions/*.jsonl`

JSONL files may embed **absolute file paths** from the conversation history. move-workspace v2 must rewrite prefixes `--source` → `--dest`.

## Global DB

Some path references may also appear in `%APPDATA%\Code\User\globalStorage\state.vscdb`. Inventory during dry-run on the pilot project (`Planificacion_2.0`).

## workspace.json

Same `folder` URI pattern as Cursor for single-folder workspaces:

```json
{
  "folder": "file:///D:/Proyectos/Planificacion_2.0"
}
```

Multi-root `.code-workspace` files: out of scope — see `docs/new-features.md`.

## Parent workspace

Same rule as Cursor: if `D:\Proyectos` is an open workspace, chats may reference paths under a child folder; those prefixes must be rewritten when the child moves.

## What move-workspace will change (v2)

| Location | Action |
|----------|--------|
| `workspaceStorage/.../workspace.json` | Update folder URI |
| `workspaceStorage/.../state.vscdb` | Rewrite paths; update chat index |
| `workspaceStorage/.../chatSessions/*.jsonl` | Rewrite path prefixes |
| `globalStorage/state.vscdb` | Rewrite if paths found under `--source` |

## Out of scope

- VS Code Insiders (`Code - Insiders\User`)
- Custom `--user-data-dir`
- cursaves (no VS Code support)

## TODO (v2 implementation)

1. Export sample keys from `Planificacion_2.0` workspace hash on dev machine.
2. Document exact `ItemTable` / `cursorDiskKV` keys used by Copilot chat.
3. Align dry-run inventory with Cursor report format.
