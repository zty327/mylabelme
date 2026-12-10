from __future__ import annotations

import sys
from pathlib import Path

# Output folder chosen through the in-app button. It lives only for the
# current process; by default annotations are saved next to their images.
_session_output_dir: str | None = None


def is_frozen() -> bool:
    """Return True when running from a PyInstaller-style frozen executable."""
    return bool(getattr(sys, "frozen", False))


def legacy_resource(name: str) -> Path | None:
    """Return a bundled resource path when running frozen.

    Only .labelmerc still uses this; labels/flags are external files.
    """
    if not is_frozen():
        return None

    meipass = getattr(sys, "_MEIPASS", None)
    if not meipass:
        return None

    path = Path(meipass) / "labelme" / "_legacy_data" / name
    return path if path.is_file() else None


def external_resource(name: str) -> Path | None:
    """Return a user-editable config file next to the frozen executable.

    labels.txt, flags.txt and label-flags.json are intentionally NOT bundled:
    they live beside labelme.exe so users can edit them without rebuilding.
    Explicit --labels / --flags / --label-flags arguments still take precedence.
    """
    if not is_frozen():
        return None
    executable = Path(getattr(sys, "executable", "") or "")
    if not executable.name:
        return None
    path = executable.parent / name
    return path if path.is_file() else None


def annotation_output_dir() -> str | None:
    """Output folder chosen in this session, or None to use the image folder."""
    return _session_output_dir


def set_session_output_dir(path: str | None) -> None:
    """Set the output folder chosen through the UI for this process only."""
    global _session_output_dir
    _session_output_dir = path
