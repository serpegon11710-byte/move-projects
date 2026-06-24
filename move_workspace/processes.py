"""Detect running Cursor / VS Code processes (strict block)."""

from __future__ import annotations

import subprocess
import sys


def _tasklist_image_names() -> set[str]:
  names: set[str] = set()
  try:
    result = subprocess.run(
      ["tasklist", "/FO", "CSV", "/NH"],
      capture_output=True,
      text=True,
      check=False,
      creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
    )
  except OSError:
    return names
  for line in result.stdout.splitlines():
    line = line.strip()
    if not line:
      continue
    # CSV: "Image Name","PID",...
    if line.startswith('"'):
      end = line.find('"', 1)
      if end > 1:
        names.add(line[1:end].lower())
  return names


def find_blocking_editors() -> list[str]:
  """Return human-readable names of editors that must be closed."""
  images = _tasklist_image_names()
  blocking: list[str] = []
  if "cursor.exe" in images:
    blocking.append("Cursor")
  if "code.exe" in images:
    blocking.append("Visual Studio Code")
  return blocking
