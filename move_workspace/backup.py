"""Backup and restore editor storage (skeleton)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from move_workspace.paths import get_backups_dir, normalize_windows_path


@dataclass
class BackupManifest:
  source: str
  dest: str
  started_at: str
  editors: list[str]
  dry_run: bool = False

  def to_dict(self) -> dict:
    return {
      "source": self.source,
      "dest": self.dest,
      "started_at": self.started_at,
      "editors": self.editors,
      "dry_run": self.dry_run,
    }


def backup_leaf_name(source: Path) -> str:
  return source.name or normalize_windows_path(source).replace(":", "")


def backup_timestamp() -> str:
  return datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")


def backup_dir_for_run(source: Path, timestamp: str | None = None) -> Path:
  ts = timestamp or backup_timestamp()
  return get_backups_dir() / backup_leaf_name(source) / ts


def write_manifest(path: Path, manifest: BackupManifest) -> None:
  path.parent.mkdir(parents=True, exist_ok=True)
  path.write_text(json.dumps(manifest.to_dict(), indent=2), encoding="utf-8")


def list_backups_for_source(source: Path) -> list[Path]:
  root = get_backups_dir() / backup_leaf_name(source)
  if not root.is_dir():
    return []
  return sorted(
    (p for p in root.iterdir() if p.is_dir()),
    key=lambda p: p.name,
    reverse=True,
  )
