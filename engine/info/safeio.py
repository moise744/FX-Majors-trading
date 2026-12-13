"""Crash-safe file helpers (power cut, laptop closed, process killed).

atomic_write_bytes: write to a temporary file in the same folder, flush to disk, then os.replace; a reader sees either
the old file or the complete new one, never a half-written file.
append_line: append one line durably; if the file does not end with a newline (a previous write was cut off), a newline
is added first so the cut-off line stays isolated and readers can skip it.
read_jsonl: yield the valid JSON lines, skipping a cut-off or corrupt line instead of crashing."""
from __future__ import annotations

import json
import os
from pathlib import Path


def atomic_write_bytes(path: Path, data: bytes) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def atomic_write_text(path: Path, text: str) -> None:
    atomic_write_bytes(path, text.encode("utf-8"))


def append_line(path: Path, line: str) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    needs_nl = path.exists() and path.stat().st_size > 0 and open(path, "rb").read()[-1:] != b"\n" if path.exists() else False
    with open(path, "ab") as f:
        if needs_nl:
            f.write(b"\n")
        f.write(line.rstrip("\n").encode("utf-8") + b"\n")
        f.flush()
        os.fsync(f.fileno())


def read_jsonl(path: Path):
    path = Path(path)
    if not path.exists():
        return
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue          # a line cut off by a power loss: skipped, never fatal
