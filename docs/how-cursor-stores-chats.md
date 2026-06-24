# How Cursor Stores Chat Data

**Validated for:** Windows, Cursor stable (user data under `%APPDATA%`).  
**Based on:** reverse-engineering documented in [cursaves](https://github.com/Callum-Ward/cursaves) (`docs/how-cursor-stores-chats.md`, February 2026). Format is **unofficial** and may change with Cursor updates.

## Overview

Cursor stores chat data **locally** on the machine running the UI. For move-workspace on Windows:

```
%APPDATA%\Cursor\User\
├── globalStorage\
│   └── state.vscdb              # All conversation content (large)
└── workspaceStorage\
    └── <opaque-hash>\
        ├── workspace.json       # Maps hash → project folder URI
        └── state.vscdb          # Sidebar index (small)

%USERPROFILE%\.cursor\projects\
└── <sanitized-path>\            # e.g. d-Proyectos-Planificacion-2-0
    └── agent-transcripts\       # Auxiliary logs (v1: rewrite paths)
```

## Two databases

### Workspace DB (per opened folder)

**Path:** `workspaceStorage/{hash}/state.vscdb`

**Key:** `composer.composerData` in table `ItemTable` — JSON list of conversations (sidebar). Metadata only (`composerId`, name, timestamps).

### Global DB (shared)

**Path:** `globalStorage/state.vscdb`

**Tables:** `ItemTable`, `cursorDiskKV`

**Key patterns** (all required for full agent continuation):

| Key pattern | Content |
|-------------|---------|
| `composerData:{composerId}` | Conversation metadata and message index |
| `bubbleId:{composerId}:{bubbleId}` | Message bodies |
| `checkpointId:{composerId}:{checkpointId}` | Agent workspace snapshots |
| `messageRequestContext:{composerId}:{messageId}` | Request context |
| `composer.content.{hash}` | Content-addressed blobs |

Missing checkpoints → agent resume fails with **"Blob not found"**.

## workspace.json

```json
{
  "folder": "file:///D:/Proyectos/Planificacion_2.0"
}
```

Variants move-workspace must handle when rewriting:

- `D:\Proyectos\...` and `D:/Proyectos/...`
- `file:///D:/...` and URL-encoded drive (`file:///d%3A/...`)

The **hash folder name** is opaque; Cursor resolves the project via `workspace.json`, not via hash algorithm.

## Parent workspace

If you open `D:\Proyectos` and chats reference files under `D:\Proyectos\Planificacion_2.0`, moving the child requires rewriting those **absolute path prefixes** in the **parent** workspace global/workspace DBs too (v1 requirement).

## Agent transcripts

Under `%USERPROFILE%\.cursor\projects\`. Cursor does **not** load chats from here; they are supplementary. move-workspace **v1 rewrites** paths so logs stay consistent.

## What move-workspace changes (v1)

| Location | Action |
|----------|--------|
| `workspaceStorage/.../workspace.json` (source hash) | Update `folder` URI to `--dest` |
| `workspaceStorage/.../state.vscdb` (source + parent) | Rewrite path prefixes |
| `globalStorage/state.vscdb` | Rewrite prefixes for all keys referencing `--source` |
| `%USERPROFILE%\.cursor\projects\...` | Rename/rewrite sanitized path if present |
| Project folder | `Move-Item` `--source` → `--dest` |

## SQLite notes

- WAL mode: copy `.vscdb`, `-wal`, `-shm` together for consistent backup.
- Values are typically UTF-8 JSON in BLOB columns.

## Out of scope (v1)

- Multi-root `.code-workspace` (`"workspace":` in JSON)
- Child workspaces registered under `--source`
- Insiders / custom user-data dirs
- `vscode-remote://` SSH workspaces

See `docs/new-features.md`.

## Further reading

Full format details (message structure, checkpoints, SSH):  
[github.com/Callum-Ward/cursaves — docs/how-cursor-stores-chats.md](https://github.com/Callum-Ward/cursaves/blob/main/docs/how-cursor-stores-chats.md)
