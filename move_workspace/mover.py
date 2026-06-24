"""Orchestration: validate, dry-run, move, rollback."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from move_workspace import cursor_storage, vscode_storage
from move_workspace.backup import (
  BackupManifest,
  backup_dir_for_run,
  backup_timestamp,
  list_backups_for_source,
  write_manifest,
)
from move_workspace.paths import (
  ensure_windows,
  get_backups_dir,
  has_code_workspace_file,
  is_subpath,
  normalize_windows_path,
  path_prefix_variants,
  resolve_path,
)
from move_workspace.processes import find_blocking_editors


class MoveWorkspaceError(Exception):
  pass


@dataclass
class MovePlan:
  source: Path
  dest: Path
  create_parent: bool
  dry_run: bool
  rollback: bool
  backup_id: str | None = None
  cwd: Path = field(default_factory=Path.cwd)

  @property
  def dest_parent(self) -> Path:
    return self.dest.parent


@dataclass
class DryRunReport:
  source: Path
  dest: Path
  would_create_parent: bool
  cursor_workspace_hashes: list[str] = field(default_factory=list)
  cursor_child_workspaces: list[str] = field(default_factory=list)
  cursor_parent_workspaces: list[str] = field(default_factory=list)
  cursor_transcript_dir: str | None = None
  vscode_workspace_hashes: list[str] = field(default_factory=list)
  path_prefix_count: int = 0
  backup_path: str | None = None
  warnings: list[str] = field(default_factory=list)
  blockers: list[str] = field(default_factory=list)


def validate_plan(plan: MovePlan) -> DryRunReport:
  ensure_windows()
  report = DryRunReport(
    source=plan.source,
    dest=plan.dest,
    would_create_parent=False,
  )

  blocking = find_blocking_editors()
  if blocking:
    report.blockers.append(
      "Close these editors before running: " + ", ".join(blocking)
    )

  if not plan.source.is_dir():
    report.blockers.append(f"Source does not exist or is not a directory: {plan.source}")

  if plan.dest.exists():
    report.blockers.append(f"Destination already exists: {plan.dest}")

  if normalize_windows_path(plan.source) == normalize_windows_path(plan.dest):
    report.blockers.append("Source and destination are the same path.")

  if plan.source.is_dir() and is_subpath(plan.dest, plan.source):
    report.blockers.append("Destination cannot be inside the source directory.")

  if not plan.dest_parent.is_dir():
    if plan.create_parent:
      report.would_create_parent = True
    else:
      report.blockers.append(
        f"Destination parent does not exist: {plan.dest_parent}. "
        "Use --create-parent to create it."
      )

  if plan.source.is_dir():
    if has_code_workspace_file(plan.source):
      report.blockers.append(
        "Source contains a .code-workspace file (multi-root). "
        "Not supported in v1. See docs/new-features.md."
      )

    children = cursor_storage.find_child_workspaces_under(plan.source)
    if children:
      report.cursor_child_workspaces = [c.folder_path for c in children]
      report.blockers.append(
        "Source has child IDE workspaces registered under it "
        f"({len(children)} found). Not supported in v1."
      )

  cursor_hits = cursor_storage.find_workspaces_for_path(plan.source)
  report.cursor_workspace_hashes = [h.hash_dir.name for h in cursor_hits]
  if not cursor_hits:
    report.warnings.append("No Cursor workspaceStorage entry found for source.")

  parent_hits = cursor_storage.find_parent_workspaces_referencing_prefix(plan.source)
  report.cursor_parent_workspaces = [h.hash_dir.name for h in parent_hits]

  transcript = cursor_storage.cursor_transcript_dir_for(plan.source)
  if transcript:
    report.cursor_transcript_dir = str(transcript)

  vscode_hits = vscode_storage.find_workspaces_for_path(plan.source)
  report.vscode_workspace_hashes = [h.hash_dir.name for h in vscode_hits]
  if vscode_hits and not plan.rollback:
    report.warnings.append(
      "VS Code workspace(s) found for source. VS Code migration is v2 "
      "(not implemented in this skeleton)."
    )

  report.path_prefix_count = len(path_prefix_variants(plan.source))
  if not plan.rollback and not report.blockers:
    report.backup_path = str(backup_dir_for_run(plan.source))

  return report


def print_report(report: DryRunReport, *, dry_run: bool) -> None:
  title = "DRY-RUN" if dry_run else "VALIDATION"
  print(f"=== move-workspace {title} ===")
  print(f"Source:      {report.source}")
  print(f"Destination: {report.dest}")
  if report.would_create_parent:
    print(f"Would create parent: {report.dest.parent}")
  if report.backup_path:
    print(f"Backup path: {report.backup_path}")
  print(f"Path prefix variants to rewrite: {report.path_prefix_count}")
  if report.cursor_workspace_hashes:
    print(f"Cursor workspace hash(es): {', '.join(report.cursor_workspace_hashes)}")
  if report.cursor_parent_workspaces:
    print(f"Cursor parent workspace hash(es) to patch: {', '.join(report.cursor_parent_workspaces)}")
  if report.cursor_transcript_dir:
    print(f"Cursor transcripts: {report.cursor_transcript_dir}")
  if report.vscode_workspace_hashes:
    print(f"VS Code workspace hash(es): {', '.join(report.vscode_workspace_hashes)}")
  for w in report.warnings:
    print(f"WARNING: {w}")
  for b in report.blockers:
    print(f"BLOCKER: {b}")


def run_dry_run(plan: MovePlan) -> int:
  report = validate_plan(plan)
  print_report(report, dry_run=True)
  return 1 if report.blockers else 0


def run_move(plan: MovePlan) -> int:
  report = validate_plan(plan)
  print_report(report, dry_run=False)
  if report.blockers:
    return 1

  if plan.dry_run:
    return 0

  ts = backup_timestamp()
  backup_dir = backup_dir_for_run(plan.source, ts)
  manifest = BackupManifest(
    source=str(plan.source),
    dest=str(plan.dest),
    started_at=ts,
    editors=["cursor"],
    dry_run=False,
  )
  write_manifest(backup_dir / "manifest.json", manifest)

  if report.would_create_parent:
    plan.dest_parent.mkdir(parents=True, exist_ok=True)

  # TODO(v1): copy workspaceStorage, globalStorage slices, transcripts into backup_dir
  # TODO(v1): shutil.move source -> dest
  # TODO(v1): rewrite workspace.json + SQLite path prefixes
  # TODO(v2): VS Code workspaceStorage, chatSessions, state.vscdb

  print()
  print("Move execution is not implemented yet (skeleton).")
  print(f"Manifest written: {backup_dir / 'manifest.json'}")
  print("Next step: implement Cursor storage rewrite (v1).")
  return 2


def run_rollback(plan: MovePlan) -> int:
  report = validate_plan_for_rollback(plan)
  print_report_rollback(report, dry_run=plan.dry_run)
  if report.blockers:
    return 1
  if plan.dry_run:
    return 0
  print()
  print("Rollback execution is not implemented yet (skeleton).")
  return 2


@dataclass
class RollbackReport:
  source: Path
  dest: Path
  backup_dir: Path | None
  blockers: list[str] = field(default_factory=list)
  warnings: list[str] = field(default_factory=list)


def validate_plan_for_rollback(plan: MovePlan) -> RollbackReport:
  ensure_windows()
  report = RollbackReport(source=plan.source, dest=plan.dest, backup_dir=None)

  blocking = find_blocking_editors()
  if blocking:
    report.blockers.append(
      "Close these editors before running: " + ", ".join(blocking)
    )

  backups = list_backups_for_source(plan.source)
  if not backups:
    report.blockers.append(f"No backups found under {get_backups_dir() / plan.source.name}")
    return report

  if plan.backup_id:
    candidate = get_backups_dir() / plan.source.name / plan.backup_id
    if not candidate.is_dir():
      report.blockers.append(f"Backup not found: {candidate}")
      return report
    report.backup_dir = candidate
  else:
    report.backup_dir = backups[0]
    if len(backups) > 1:
      report.warnings.append(f"Using latest backup: {report.backup_dir.name}")

  return report


def print_report_rollback(report: RollbackReport, *, dry_run: bool) -> None:
  title = "DRY-RUN ROLLBACK" if dry_run else "ROLLBACK"
  print(f"=== move-workspace {title} ===")
  print(f"Source (restore target): {report.source}")
  print(f"Destination (current):   {report.dest}")
  if report.backup_dir:
    print(f"Backup: {report.backup_dir}")
  for w in report.warnings:
    print(f"WARNING: {w}")
  for b in report.blockers:
    print(f"BLOCKER: {b}")


def build_plan(
  *,
  source: str,
  dest: str,
  create_parent: bool,
  dry_run: bool,
  rollback: bool,
  backup_id: str | None,
  cwd: Path | None = None,
) -> MovePlan:
  base = cwd or Path.cwd()
  return MovePlan(
    source=resolve_path(source, base),
    dest=resolve_path(dest, base),
    create_parent=create_parent,
    dry_run=dry_run,
    rollback=rollback,
    backup_id=backup_id,
    cwd=base,
  )
