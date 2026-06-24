"""Cursor workspaceStorage / globalStorage discovery (v1)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from move_workspace.paths import (
  get_cursor_projects_dir,
  get_cursor_user_dir,
  is_subpath,
  normalize_windows_path,
  path_from_workspace_uri,
  sanitize_project_path_for_cursor,
)


@dataclass
class WorkspaceHit:
  editor: str
  hash_dir: Path
  folder_path: str


def iter_cursor_workspace_json_files() -> list[Path]:
  root = get_cursor_user_dir() / "workspaceStorage"
  if not root.is_dir():
    return []
  return [p for ws in root.iterdir() if ws.is_dir() for p in [ws / "workspace.json"] if p.is_file()]


def folder_path_from_workspace_json(ws_json: Path) -> str | None:
  try:
    data = json.loads(ws_json.read_text(encoding="utf-8"))
  except (OSError, json.JSONDecodeError):
    return None
  if "workspace" in data:
    return None
  return path_from_workspace_uri(data.get("folder", ""))


def is_multi_root_workspace(ws_json: Path) -> bool:
  try:
    data = json.loads(ws_json.read_text(encoding="utf-8"))
  except (OSError, json.JSONDecodeError):
    return False
  return "workspace" in data


def find_workspaces_for_path(target: Path, editor: str = "cursor") -> list[WorkspaceHit]:
  if editor != "cursor":
    return []
  hits: list[WorkspaceHit] = []
  storage = get_cursor_user_dir() / "workspaceStorage"
  if not storage.is_dir():
    return hits
  for ws_dir in storage.iterdir():
    if not ws_dir.is_dir():
      continue
    ws_json = ws_dir / "workspace.json"
    if not ws_json.is_file():
      continue
    folder = folder_path_from_workspace_json(ws_json)
    if folder is None:
      continue
    if normalize_windows_path(Path(folder)) == normalize_windows_path(target):
      hits.append(WorkspaceHit("cursor", ws_dir, folder))
  return hits


def find_child_workspaces_under(source: Path, editor: str = "cursor") -> list[WorkspaceHit]:
  """Workspaces whose folder is a strict subpath of source."""
  if editor != "cursor":
    return []
  hits: list[WorkspaceHit] = []
  storage = get_cursor_user_dir() / "workspaceStorage"
  if not storage.is_dir():
    return hits
  for ws_dir in storage.iterdir():
    if not ws_dir.is_dir():
      continue
    ws_json = ws_dir / "workspace.json"
    if not ws_json.is_file():
      continue
    if is_multi_root_workspace(ws_json):
      continue
    folder = folder_path_from_workspace_json(ws_json)
    if folder is None:
      continue
    folder_path = Path(folder)
    if is_subpath(folder_path, source):
      hits.append(WorkspaceHit("cursor", ws_dir, folder))
  return hits


def find_parent_workspaces_referencing_prefix(source: Path) -> list[WorkspaceHit]:
  """Workspaces (typically parent) whose JSON/DB may reference paths under source."""
  parent = source.parent
  hits = find_workspaces_for_path(parent, editor="cursor")
  return hits


def cursor_transcript_dir_for(source: Path) -> Path | None:
  projects = get_cursor_projects_dir()
  sanitized = sanitize_project_path_for_cursor(str(source))
  candidate = projects / sanitized
  if candidate.is_dir():
    return candidate
  return None


def cursor_global_db_path() -> Path:
  return get_cursor_user_dir() / "globalStorage" / "state.vscdb"
