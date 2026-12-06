"""Atomic, lock-protected JSON and JSONL I/O helpers (POSIX + Windows)."""

import json
import os
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Callable

if sys.platform == "win32":
    import msvcrt
else:
    import fcntl


def _replace_with_retry(src: Path, dst: Path, attempts: int = 5, delay: float = 0.03) -> None:
    """Atomically replace `dst` with `src`, retrying brief Windows sharing violations."""
    for attempt in range(attempts):
        try:
            os.replace(src, dst)
            return
        except PermissionError:
            if sys.platform != "win32" or attempt == attempts - 1:
                raise
            time.sleep(delay * (attempt + 1))


@contextmanager
def file_lock(path: Path):
    """Acquire an exclusive advisory lock on a sibling lockfile (POSIX flock / Windows msvcrt)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = path.parent / f".{path.name}.lock"
    if sys.platform == "win32":
        with lock_path.open("a+b") as lock_file:
            if lock_file.tell() == 0:
                lock_file.write(b"\0")
                lock_file.flush()
            locked = False
            for attempt in range(50):
                try:
                    lock_file.seek(0)
                    msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
                    locked = True
                    break
                except OSError:
                    if attempt == 49:
                        raise
                    time.sleep(0.05)
            try:
                yield
            finally:
                if locked:
                    lock_file.seek(0)
                    msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
    else:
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
            mode="w", encoding="utf-8", newline="\n", dir=path.parent, delete=False
        ) as tmp:
            temp = Path(tmp.name)
            tmp.write(text)
            tmp.flush()
            os.fsync(tmp.fileno())
        _replace_with_retry(temp, path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def atomic_write_json(path: Path, data: Any, *, sort_keys: bool = False) -> None:
    """Write JSON atomically under an exclusive lock."""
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
    """Read-modify-write a JSON file under an exclusive lock with atomic replace."""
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
    """Append a single JSON line under an exclusive lock."""
    line = json.dumps(record, sort_keys=True) + "\n"
    with file_lock(path):
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(line)
            fh.flush()
            os.fsync(fh.fileno())


def fault(point: str) -> None:
    """Test-only crash point: exits 137 when ATLAS_TEST=1 and ATLAS_FAULT_AT names this point."""
    if os.environ.get("ATLAS_TEST") == "1" and os.environ.get("ATLAS_FAULT_AT") == point:
        os._exit(137)
