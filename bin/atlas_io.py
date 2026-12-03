"""Atomic, flock-protected JSON and JSONL I/O helpers for Orca Consulting Firm v5."""

import fcntl
import json
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Callable


@contextmanager
def file_lock(path: Path):
    """Acquire an exclusive advisory flock on a sibling lockfile for `path`."""
    path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = path.parent / f".{path.name}.lock"
    with lock_path.open("a+", encoding="utf-8") as lock_file:
        fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)


def atomic_write_text(path: Path, text: str) -> None:
    """Write text to a temp file in the same directory and atomically os.replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, delete=False
        ) as tmp:
            temp = Path(tmp.name)
            tmp.write(text)
            tmp.flush()
            os.fsync(tmp.fileno())
        os.replace(temp, path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def atomic_write_json(path: Path, data: Any, *, sort_keys: bool = False) -> None:
    """Write JSON atomically under an exclusive flock."""
    with file_lock(path):
        atomic_write_text(
            path,
            json.dumps(data, indent=2, sort_keys=sort_keys) + "\n",
        )


def locked_update_json(
    path: Path,
    default_factory: Callable[[], Any],
    updater: Callable[[Any], Any],
    *,
    sort_keys: bool = False,
) -> Any:
    """Read-modify-write a JSON file under an exclusive flock with atomic replace."""
    with file_lock(path):
        if path.exists():
            current = json.loads(path.read_text(encoding="utf-8"))
        else:
            current = default_factory()
        updated = updater(current)
        atomic_write_text(
            path,
            json.dumps(updated, indent=2, sort_keys=sort_keys) + "\n",
        )
        return updated


def append_jsonl(path: Path, record: dict) -> None:
    """Append a single JSON line under an exclusive flock."""
    line = json.dumps(record, sort_keys=True) + "\n"
    with file_lock(path):
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(line)
            fh.flush()
            os.fsync(fh.fileno())
