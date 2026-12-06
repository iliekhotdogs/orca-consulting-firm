"""Cross-platform fake CLI script helper for offline tests (POSIX + Windows)."""

import stat
import sys
from pathlib import Path
import os

# Offline tests drive the CLI directly; the background watcher would race their call counts.
os.environ.setdefault("ATLAS_NO_WATCH", "1")


def write_fake_script(directory: Path, name: str, python_body: str) -> Path:
    """Create an executable Python fake CLI in `directory` that works on POSIX and Windows."""
    directory.mkdir(parents=True, exist_ok=True)
    if sys.platform == "win32":
        py_path = directory / f"{name}.py"
        py_path.write_text(python_body, encoding="utf-8")
        cmd_path = directory / f"{name}.cmd"
        cmd_path.write_text(
            f'@echo off\r\n"{sys.executable}" "{py_path}" %*\r\n',
            encoding="utf-8",
        )
        return cmd_path
    script = directory / name
    if not python_body.startswith("#!"):
        python_body = f"#!{sys.executable}\n" + python_body
    script.write_text(python_body, encoding="utf-8")
    script.chmod(script.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return script
