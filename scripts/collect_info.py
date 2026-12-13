"""Forward capture of the Information Archive (RESEARCH_RULES.md v6 §9). Run every 15 minutes by Windows Task Scheduler.

Fetches each due source (engine/info/sources.py), stores raw bytes unchanged with collection time and SHA-256
(engine/info/rawstore.py), and logs each run (data/archive/runs.jsonl), including the gap since the previous run,
so that missed periods (PC off, no internet) are visible, never silently filled.
Client name is generic; no personal details are sent.

Usage: python scripts/collect_info.py [--force] [--only SRC-ID]
"""
import argparse, json, shutil, sys, time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import requests
from engine.info.rawstore import ROOT, store
from engine.info.safeio import append_line, atomic_write_text
from engine.info.sources import SOURCES

UA = {"User-Agent": "fx-research-collector/1.0"}
STATE = ROOT / "state.json"; RUNS = ROOT / "runs.jsonl"; LOCK = ROOT / "collect.lock"


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--force", action="store_true"); ap.add_argument("--only")
    a = ap.parse_args()
    ROOT.mkdir(parents=True, exist_ok=True)
    if LOCK.exists() and time.time() - LOCK.stat().st_mtime < 1800:
        print("another run is in progress; exiting"); return
    LOCK.write_text(datetime.now(timezone.utc).isoformat())
    try:
        free_gb = shutil.disk_usage(ROOT).free / 1e9
        if free_gb < 2:   # disk guard: never fill the owner's disk; the gap is logged and visible
            append_line(RUNS, json.dumps(dict(start_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"), error=f"disk free {free_gb:.1f} GB < 2 GB: run skipped")))
            print("disk almost full; run skipped"); return
        try:
            state = json.loads(STATE.read_text()) if STATE.exists() else {}
        except json.JSONDecodeError:
            state = {}            # unreadable state only means every source is checked now: safe
        start = datetime.now(timezone.utc)
        # quick internet check: without it, every source would wait for its own 60 s timeout and one offline run would
        # take about 20 minutes and block the next scheduled run
        online = False
        for test in ("https://www.federalreserve.gov/feeds/press_all.xml", "https://www.ecb.europa.eu/rss/press.html"):
            try:
                requests.head(test, headers=UA, timeout=10); online = True; break
            except Exception:
                pass
        if not online:
            prev = state.get("_last_run")
            gap = round((start - datetime.fromisoformat(prev)).total_seconds() / 60, 1) if prev else None
            state["_last_run"] = start.isoformat()
            atomic_write_text(STATE, json.dumps(state, indent=1))
            append_line(RUNS, json.dumps(dict(start_utc=start.isoformat(timespec="seconds"), end_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                              gap_min_since_prev=gap, ok=0, changed=0, failed=0, skipped=0, offline=True)))
            print("no internet: run recorded as offline"); return
        prev = state.get("_last_run")
        gap = round((start - datetime.fromisoformat(prev)).total_seconds() / 60, 1) if prev else None
        ok = err = changed = skipped = 0
        for s in SOURCES:
            if a.only and s["src_id"] != a.only: continue
            key = f"{s['src_id']}|{s['name']}"
            last = state.get(key)
            if not a.force and last and (start - datetime.fromisoformat(last)).total_seconds() < s["every_min"] * 60 - 30:
                skipped += 1; continue
            url = s["url"](start) if callable(s["url"]) else s["url"]
            try:
                r = requests.get(url, headers=UA, timeout=60)
                e = store(s["src_id"], s["name"], r.content, url, r.status_code,
                          error=None if r.status_code == 200 else f"HTTP {r.status_code}")
            except Exception as ex:  # network errors are logged, never hidden
                e = store(s["src_id"], s["name"], None, url, None, error=repr(ex)[:300])
            if e["status"] == 200: ok += 1; changed += bool(e["changed"])
            else: err += 1; print(f"  FAIL {key}: {e['error']}")
            if e["status"] == 200:
                state[key] = e["collected_utc"]   # failures are retried on the next run
            time.sleep(1)
        end = datetime.now(timezone.utc); state["_last_run"] = start.isoformat()
        atomic_write_text(STATE, json.dumps(state, indent=1))   # never a half-written state file
        run = dict(start_utc=start.isoformat(timespec="seconds"), end_utc=end.isoformat(timespec="seconds"),
                   gap_min_since_prev=gap, ok=ok, changed=changed, failed=err, skipped=skipped)
        append_line(RUNS, json.dumps(run))
        print(json.dumps(run))
    finally:
        LOCK.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
