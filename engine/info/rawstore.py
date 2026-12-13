"""Raw store (RESEARCH_RULES.md v6 §9.2).

Every retrieval is logged in data/archive/manifest.jsonl with its URL, collection time (UTC),
HTTP status, size and SHA-256. The raw bytes are written to
data/archive/<src_id>/<YYYY-MM-DD>/<HHMMSSZ>_<name>.gz (gzip of the exact bytes;
the SHA-256 is of the original bytes) only when they differ from the last stored
version of the same (src_id, name). Files are never edited; a changed download is a new version.
"""
from __future__ import annotations

import gzip
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from engine.info.safeio import append_line, atomic_write_bytes, read_jsonl

ROOT = Path(__file__).resolve().parents[2] / "data" / "archive"


def _manifest(root: Path) -> Path:
    return root / "manifest.jsonl"


def last_entry(src_id: str, name: str, root: Path = ROOT) -> dict | None:
    """Most recent manifest entry that stored bytes for (src_id, name)."""
    m = _manifest(root)
    if not m.exists():
        return None
    last = None
    for e in read_jsonl(m):        # tolerant: a line cut off by a power loss is skipped
        if e.get("src_id") == src_id and e.get("name") == name and e.get("sha256"):
            last = e
    return last


def store(src_id: str, name: str, content: bytes | None, url: str, status: int | None,
          collected_utc: datetime | None = None, error: str | None = None, root: Path = ROOT) -> dict:
    """Record one retrieval. Returns the manifest entry written."""
    t = (collected_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
    entry = {"src_id": src_id, "name": name, "url": url, "collected_utc": t.isoformat(timespec="seconds"),
             "status": status, "error": error, "size": None, "sha256": None, "changed": None, "path": None}
    if content is not None and status == 200:
        sha = hashlib.sha256(content).hexdigest()
        prev = last_entry(src_id, name, root)
        changed = prev is None or prev["sha256"] != sha
        if changed:
            d = root / src_id / t.strftime("%Y-%m-%d")
            d.mkdir(parents=True, exist_ok=True)
            p = d / f"{t.strftime('%H%M%SZ')}_{name}.gz"
            atomic_write_bytes(p, gzip.compress(content, mtime=0))   # never a half-written file
            path = str(p.relative_to(root)).replace("\\", "/")
        else:
            path = prev["path"]
        entry.update(size=len(content), sha256=sha, changed=changed, path=path)
    root.mkdir(parents=True, exist_ok=True)
    append_line(_manifest(root), json.dumps(entry))   # durable append; the file is written before its manifest line
    return entry


def read(path: str, root: Path = ROOT) -> bytes:
    """Return the exact original bytes of a stored version (manifest 'path')."""
    return gzip.decompress((root / path).read_bytes())
