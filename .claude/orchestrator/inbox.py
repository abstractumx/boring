"""
Inbox lifecycle (G-60, G-19).

    inbox/             queued       a message nobody has taken yet
    inbox/processing/  processing   claimed by the cycle that is running
    inbox/done/        done         handled; never taken again
    inbox/archive/     (set aside)  history kept off the bus

A message changes state by rename, which is atomic on one filesystem, so two cycles can never take
the same file. An id that is already in done/ is never handled twice, whatever its file name.
Only one cycle runs at a time: `cycle_lock` holds an exclusive lock on inbox/.cycle.lock.
"""

import fcntl
import json
import os
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, List, Optional, Tuple

PROCESSING, DONE, ARCHIVE = "processing", "done", "archive"
# Folder (relative to inbox/) -> the state shown on the bus. archive/ is not on the bus.
STATES = {"": "queued", PROCESSING: "processing", DONE: "done"}

Entry = Tuple[Path, dict]


class CycleBusy(RuntimeError):
    """Another cycle holds the lock."""


def _read(path: Path) -> Optional[dict]:
    try:
        raw = json.loads(path.read_text())
    except Exception:
        return None
    return raw if isinstance(raw, dict) else None


def _folder(inbox_dir: Path, state: str) -> Path:
    return inbox_dir / state if state else inbox_dir


def entries(inbox_dir: Path, folder: str = "") -> List[Entry]:
    """(path, message) for every readable message in one folder, oldest first."""
    d = _folder(inbox_dir, folder)
    if not d.exists():
        return []
    out = [(p, raw) for p in d.glob("*.json") if (raw := _read(p)) is not None]
    out.sort(key=lambda e: (str(e[1].get("timestamp") or ""), e[0].name))
    return out


def done_ids(inbox_dir: Path) -> set:
    return {raw["id"] for _, raw in entries(inbox_dir, DONE) if raw.get("id")}


def _move(path: Path, dest_dir: Path) -> Optional[Path]:
    """Rename `path` into `dest_dir`. None if it is gone (someone else moved it first)."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / path.name
    n = 1
    while dest.exists():  # same file name already there: keep both
        dest = dest_dir / f"{path.stem}.{n}{path.suffix}"
        n += 1
    try:
        os.rename(path, dest)
    except FileNotFoundError:
        return None
    return dest


def claim(inbox_dir: Path, path: Path) -> Optional[Path]:
    """queued -> processing. None if another cycle took the file first."""
    return _move(path, inbox_dir / PROCESSING)


def done(inbox_dir: Path, path: Path) -> Optional[Path]:
    """queued or processing -> done."""
    return _move(path, inbox_dir / DONE)


def release(inbox_dir: Path, path: Path) -> Optional[Path]:
    """processing -> queued: the message was not fully handled and can be taken again."""
    return _move(path, inbox_dir)


def archive(inbox_dir: Path, path: Path) -> Optional[Path]:
    """Set a message aside. Archived messages are kept on disk and never loaded on the bus."""
    return _move(path, inbox_dir / ARCHIVE)


def recover(inbox_dir: Path) -> int:
    """Put back what a crashed cycle left in processing/. Call only while holding the cycle lock."""
    return sum(1 for p, _ in entries(inbox_dir, PROCESSING) if release(inbox_dir, p))


@contextmanager
def cycle_lock(inbox_dir: Path) -> Iterator[None]:
    """Exclusive, non-blocking lock shared by every process that runs a cycle on this inbox."""
    inbox_dir.mkdir(parents=True, exist_ok=True)
    handle = open(inbox_dir / ".cycle.lock", "w")
    try:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as e:
            raise CycleBusy("another cycle is running") from e
        yield
    finally:
        try:
            fcntl.flock(handle, fcntl.LOCK_UN)
        finally:
            handle.close()
