"""Recursive path rewriting in JSON-like structures."""

from __future__ import annotations

from typing import Any


def rewrite_paths(data: Any, old_prefix: str, new_prefix: str) -> Any:
  """Replace old_prefix with new_prefix in string values (inspired by cursaves)."""
  if isinstance(data, str):
    if old_prefix in data:
      return data.replace(old_prefix, new_prefix)
    return data
  if isinstance(data, dict):
    return {k: rewrite_paths(v, old_prefix, new_prefix) for k, v in data.items()}
  if isinstance(data, list):
    return [rewrite_paths(item, old_prefix, new_prefix) for item in data]
  return data
