"""VS Code / Copilot storage discovery (v2 — skeleton)."""

from __future__ import annotations

from pathlib import Path

from move_workspace.cursor_storage import WorkspaceHit, folder_path_from_workspace_json, is_multi_root_workspace
from move_workspace.paths import get_vscode_user_dir, normalize_windows_path


def find_workspaces_for_path(target: Path) -> list[WorkspaceHit]:
  hits: list[WorkspaceHit] = []
  storage = get_vscode_user_dir() / "workspaceStorage"
  if not storage.is_dir():
    return hits
  for ws_dir in storage.iterdir():
    if not ws_dir.is_dir():
      continue
    ws_json = ws_dir / "workspace.json"
    if not ws_json.is_file() or is_multi_root_workspace(ws_json):
      continue
    folder = folder_path_from_workspace_json(ws_json)
    if folder is None:
      continue
    if normalize_windows_path(Path(folder)) == normalize_windows_path(target):
      hits.append(WorkspaceHit("vscode", ws_dir, folder))
  return hits


def vscode_chat_sessions_dir(ws_hash_dir: Path) -> Path:
  return ws_hash_dir / "chatSessions"


def vscode_global_db_path() -> Path:
  return get_vscode_user_dir() / "globalStorage" / "state.vscdb"
