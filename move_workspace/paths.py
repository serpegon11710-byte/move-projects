"""Platform paths and path normalization (Windows v1)."""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse


def get_cursor_user_dir() -> Path:
    """Return %APPDATA%\\Cursor\\User on Windows."""
    appdata = os.environ.get("APPDATA")
    if not appdata:
        raise RuntimeError("APPDATA is not set; cannot locate Cursor user data.")
    return Path(appdata) / "Cursor" / "User"


def get_vscode_user_dir() -> Path:
    """Return %APPDATA%\\Code\\User on Windows."""
    appdata = os.environ.get("APPDATA")
    if not appdata:
        raise RuntimeError("APPDATA is not set; cannot locate VS Code user data.")
    return Path(appdata) / "Code" / "User"


def get_cursor_projects_dir() -> Path:
    """Return %USERPROFILE%\\.cursor\\projects."""
    return Path.home() / ".cursor" / "projects"


def get_tool_root() -> Path:
    """Directory containing the installed package (for backups/)."""
    return Path(__file__).resolve().parent.parent


def get_backups_dir() -> Path:
    return get_tool_root() / "backups"


def resolve_path(path: str, base: Path | None = None) -> Path:
    """Resolve absolute or relative path (relative to base or cwd)."""
    p = Path(path)
    if p.is_absolute():
        return p.resolve()
    root = (base or Path.cwd()).resolve()
    return (root / p).resolve()


def normalize_windows_path(path: Path) -> str:
    """Canonical path string for comparison on Windows."""
    return os.path.normcase(os.path.normpath(str(path)))


def is_subpath(child: Path, parent: Path) -> bool:
    """True if child is a strict subpath of parent."""
    child_s = normalize_windows_path(child)
    parent_s = normalize_windows_path(parent)
    if child_s == parent_s:
        return False
    return child_s.startswith(parent_s + os.sep)


def path_from_workspace_uri(uri: str) -> str | None:
    """Extract a local filesystem path from a workspace.json folder URI."""
    if not uri:
        return None
    if uri.startswith("file://"):
        parsed = urlparse(uri)
        raw = unquote(parsed.path)
        # Windows: file:///D:/foo -> /D:/foo
        if re.match(r"^/[A-Za-z]:", raw):
            raw = raw[1:]
        return os.path.normpath(raw)
    return None


def workspace_json_points_to(ws_json: Path, target: Path) -> bool:
    import json

    try:
        data = json.loads(ws_json.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    if "workspace" in data:
        # Multi-root .code-workspace file — handled separately
        return False
    folder = data.get("folder", "")
    folder_path = path_from_workspace_uri(folder)
    if folder_path is None:
        return False
    return normalize_windows_path(Path(folder_path)) == normalize_windows_path(target)


def has_code_workspace_file(project_dir: Path) -> bool:
    """True if the directory contains a *.code-workspace file."""
    return any(project_dir.glob("*.code-workspace"))


def sanitize_project_path_for_cursor(project_path: str) -> str:
    """Map a project path to ~/.cursor/projects/<name> (Windows style).

    Observed example: D:\\Proyectos -> d-Proyectos
    """
    p = Path(project_path).resolve()
    parts: list[str] = []
    if p.drive:
        parts.append(p.drive.rstrip(":").lower())
    parts.extend(part for part in p.parts if part not in (p.anchor, p.drive + "\\", p.drive))
    return "-".join(parts)


def path_prefix_variants(root: Path) -> list[str]:
    """String prefixes that may appear in SQLite / JSON for a given root."""
    resolved = root.resolve()
    variants: set[str] = set()
    s = str(resolved)
    variants.add(s)
    variants.add(s.replace("\\", "/"))
    variants.add(s.lower())
    variants.add(s.replace("\\", "/").lower())
    # file:/// URIs
    forward = s.replace("\\", "/")
    variants.add(f"file:///{forward}")
    variants.add(f"file:///{forward.lower()}")
    # URL-encoded drive (file:///d%3A/...)
    if len(forward) >= 2 and forward[1] == ":":
        encoded = f"file:///{forward[0].lower()}%3A{forward[2:]}"
        variants.add(encoded)
    return sorted(variants, key=len, reverse=True)


def ensure_windows() -> None:
    if sys.platform != "win32":
        raise RuntimeError(
            "move-workspace v0.1 supports Windows only. "
            "See docs/new-features.md for macOS/Linux support."
        )
