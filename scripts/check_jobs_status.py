"""One-page status of every long-running job (owner requirement 2026-11-15: nothing left incomplete).
Usage: python scripts/check_jobs_status.py"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.info.safeio import read_jsonl

now = pd.Timestamp.now(tz="UTC")
print(f"Status at {now.tz_convert('Africa/Kigali'):%Y-%m-%d %H:%M} Kigali\n")

# 1. forward collector
runs = list(read_jsonl(ROOT / "data/archive/runs.jsonl"))
ok_runs = [r for r in runs if "end_utc" in r]
last = pd.Timestamp(ok_runs[-1]["end_utc"]) if ok_runs else None
gaps = [r for r in ok_runs if (r.get("gap_min_since_prev") or 0) > 20]
print("1. Daily collector (every 15 min)")
print(f"   last run: {last.tz_convert('Africa/Kigali'):%Y-%m-%d %H:%M} Kigali ({(now - last).total_seconds() / 60:.0f} min ago)" if last is not None else "   no runs yet")
print(f"   runs: {len(ok_runs)} | gaps over 20 min: {len(gaps)} | total missed time: {sum(r['gap_min_since_prev'] - 15 for r in gaps) / 60:.1f} h")
off = [r for r in ok_runs if r.get("offline") or (r.get("ok", 0) == 0 and r.get("failed", 0) > 0)]
print(f"   runs with no internet (every source failed): {len(off)} (about {len(off) * 15 / 60:.1f} h without collection)")
print(f"   failures in last 24 h: {sum(r['failed'] for r in ok_runs if pd.Timestamp(r['start_utc']) > now - pd.Timedelta(days=1))}\n")

# 2. GDELT backfill
G = ROOT / "data/gdelt"
print("2. GDELT news backfill 2015-02-18 -> 2020-12-31")
if (G / "COMPLETE.json").exists():
    print("   COMPLETE:", json.loads((G / "COMPLETE.json").read_text()))
else:
    m = pd.read_csv(G / "masterfilelist.txt", sep=" ", header=None, names=["s", "md5", "url"], dtype=str, on_bad_lines="skip")
    ts = m[m.url.str.contains(r"\.export\.CSV\.zip$", na=False)].url.str.extract(r"/(\d{14})\.")[0]
    total = int(((ts >= "20150218000000") & (ts <= "20201231235959")).sum())
    done = {l.strip() for l in (G / "processed.txt").read_text().splitlines() if len(l.strip()) == 14} if (G / "processed.txt").exists() else set()
    bad = [l.split("\t")[0] for l in (G / "bad_files.txt").read_text().splitlines()] if (G / "bad_files.txt").exists() else []
    lock = (G / "run.lock").read_text().strip() if (G / "run.lock").exists() else "none"
    print(f"   processed {len(done):,} of {total:,} files ({len(done) / total:.1%}) | bad-file reports {len(bad)} | running PID: {lock}")
    if done:
        print(f"   reached: {max(done)[:8]}")
print()

# 3. completed backfills (item store)
from engine.info.items import load
it = load()
print(f"3. Item store: {len(it):,} items, {it.source.nunique()} series, {it.first_known.min():%Y-%m-%d} -> {it.first_known.max():%Y-%m-%d}")
