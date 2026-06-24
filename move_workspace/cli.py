"""CLI entry point for move-workspace."""

from __future__ import annotations

import argparse
import sys

from move_workspace import __version__
from move_workspace.mover import build_plan, run_dry_run, run_move, run_rollback


def build_parser() -> argparse.ArgumentParser:
  parser = argparse.ArgumentParser(
    prog="move-workspace",
    description=(
      "Move an IDE workspace folder and re-link Cursor chat history. "
      "Use --dry-run before every real move."
    ),
  )
  parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

  parser.add_argument(
    "--source",
    required=True,
    help="Source workspace directory (absolute or relative to cwd).",
  )
  parser.add_argument(
    "--dest",
    required=True,
    help="Destination directory (must not exist unless rolling back).",
  )
  parser.add_argument(
    "--create-parent",
    action="store_true",
    help="Create the destination parent directory if it does not exist.",
  )
  parser.add_argument(
    "--dry-run",
    action="store_true",
    help="Validate and print what would happen without changing anything.",
  )
  parser.add_argument(
    "--rollback",
    action="store_true",
    help="Restore from backup and move folder dest→source if needed.",
  )
  parser.add_argument(
    "--backup",
    dest="backup_id",
    metavar="TIMESTAMP",
    help="Backup folder name for --rollback (default: latest).",
  )
  return parser


def main(argv: list[str] | None = None) -> int:
  parser = build_parser()
  args = parser.parse_args(argv)

  plan = build_plan(
    source=args.source,
    dest=args.dest,
    create_parent=args.create_parent,
    dry_run=args.dry_run,
    rollback=args.rollback,
    backup_id=args.backup_id,
  )

  if args.rollback:
    return run_rollback(plan)

  if args.dry_run:
    return run_dry_run(plan)

  return run_move(plan)


if __name__ == "__main__":
  raise SystemExit(main())
