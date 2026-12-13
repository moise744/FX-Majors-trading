"""Boundary tests for the raw store (RESEARCH_RULES.md v6 §9.2): hand-built cases."""
import hashlib
import json
from datetime import datetime, timezone

from engine.info.rawstore import last_entry, read, store

A = b"a,b\n1,2\n"
B = b"a,b\n1,3\n"


def test_store_versions_and_manifest(tmp_path):
    t1 = datetime(2026, 11, 14, 13, 30, 41, tzinfo=timezone.utc)
    e1 = store("SRC-1", "x.csv", A, "http://u", 200, t1, root=tmp_path)
    assert e1["changed"] and e1["path"] == "SRC-1/2026-11-14/133041Z_x.csv.gz"
    assert read(e1["path"], tmp_path) == A and e1["sha256"] == hashlib.sha256(A).hexdigest()
    # identical bytes later: logged, not written again, points at the stored version
    e2 = store("SRC-1", "x.csv", A, "http://u", 200, datetime(2026, 11, 14, 14, 0, tzinfo=timezone.utc), root=tmp_path)
    assert e2["changed"] is False and e2["path"] == e1["path"]
    # changed bytes (e.g. a retroactive edit): a new version, the old file untouched
    e3 = store("SRC-1", "x.csv", B, "http://u", 200, datetime(2026, 11, 15, 8, 0, tzinfo=timezone.utc), root=tmp_path)
    assert e3["changed"] and e3["path"] != e1["path"] and read(e1["path"], tmp_path) == A and read(e3["path"], tmp_path) == B
    assert last_entry("SRC-1", "x.csv", tmp_path)["sha256"] == e3["sha256"]
    lines = [json.loads(l) for l in (tmp_path / "manifest.jsonl").read_text().splitlines()]
    assert len(lines) == 3 and lines[0]["collected_utc"] == "2026-11-14T13:30:41+00:00"


def test_failures_are_logged_without_bytes(tmp_path):
    e = store("SRC-55", "rba.html", None, "http://u", None, error="timeout", root=tmp_path)
    assert e["error"] == "timeout" and e["sha256"] is None and e["path"] is None
    e = store("SRC-55", "rba.html", b"denied", "http://u", 403, error="HTTP 403", root=tmp_path)
    assert e["sha256"] is None  # non-200 content is not stored as a version
    assert last_entry("SRC-55", "rba.html", tmp_path) is None


def test_survives_a_cut_off_manifest_line(tmp_path):
    """A power cut in the middle of a manifest write must not break later runs."""
    store("SRC-1", "x.csv", A, "http://u", 200, datetime(2026, 11, 14, 13, 0, tzinfo=timezone.utc), root=tmp_path)
    with open(tmp_path / "manifest.jsonl", "ab") as f:
        f.write(b'{"src_id": "SRC-1", "name": "x.csv", "sha2')              # cut off: no closing brace, no newline
    e = store("SRC-1", "x.csv", B, "http://u", 200, datetime(2026, 11, 14, 14, 0, tzinfo=timezone.utc), root=tmp_path)
    assert e["changed"]
    assert last_entry("SRC-1", "x.csv", tmp_path)["sha256"] == e["sha256"]
    assert not list(tmp_path.rglob("*.tmp"))                                 # no temporary files left behind
