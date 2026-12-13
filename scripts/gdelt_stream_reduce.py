"""GDELT 2.0 events -> 15-minute country aggregates (SRC-67), per reports/phase3/GDELT_PLAN.md.

One file at a time (4 in parallel): download the zipped 15-minute events file, verify its MD5 against the official
master list, keep only events touching the nine economies or China (actor country or action location), aggregate
per 15-minute file and region, append to data/gdelt/agg_<year>.parquet, and discard the raw file.

Built to survive the laptop closing, sleep, power loss and no internet (owner requirement 2026-11-15):
- single instance: a PID lock file; a second start exits at once; a stale lock (dead PID) is taken over;
- no internet: a file is never skipped or marked done because of a connection error; the job waits and retries;
- a bad file (MD5 mismatch 3 times over separate attempts) is listed in bad_files.txt, never silently dropped;
- crash-safe writes: parquet files are written to a temporary file and swapped in; processed.txt is appended only
  after the data is safely on disk; a cut-off line in processed.txt is ignored; duplicates are removed on rewrite;
- completion: when nothing is left except listed bad files, COMPLETE.json is written with the counts.
first_known of an aggregate = file timestamp + 15 minutes (conservative).
Usage: python scripts/gdelt_stream_reduce.py START_YYYYMMDD END_YYYYMMDD     (started by Task Scheduler)"""
import hashlib
import io
import json
import os
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.info.safeio import append_line, atomic_write_bytes, atomic_write_text

UA = {"User-Agent": "fx-research-collector/1.0"}
OUT = Path(__file__).resolve().parents[1] / "data" / "gdelt"
OUT.mkdir(parents=True, exist_ok=True)
MASTER, DONE, LOG, BAD, LOCK = (OUT / n for n in ("masterfilelist.txt", "processed.txt", "errors.log", "bad_files.txt", "run.lock"))
WORKERS = 4
REGION_ACTOR = {"USA": "US", "JPN": "JP", "GBR": "UK", "CHE": "CH", "CAN": "CA", "AUS": "AU", "NZL": "NZ", "CHN": "CN",
                "DEU": "EA", "FRA": "EA", "ITA": "EA", "ESP": "EA", "NLD": "EA", "BEL": "EA", "AUT": "EA", "PRT": "EA",
                "IRL": "EA", "GRC": "EA", "FIN": "EA", "EUR": "EA"}
REGION_GEO = {"US": "US", "JA": "JP", "UK": "UK", "SZ": "CH", "CA": "CA", "AS": "AU", "NZ": "NZ", "CH": "CN",
              "GM": "EA", "FR": "EA", "IT": "EA", "SP": "EA", "NL": "EA", "BE": "EA", "AU": "EA", "PO": "EA",
              "EI": "EA", "GR": "EA", "FI": "EA"}
COLS = {7: "a1", 17: "a2", 28: "root", 29: "quad", 30: "gold", 31: "mentions", 34: "tone", 53: "geo"}


class NoInternet(Exception):
    pass


def log(msg):
    append_line(LOG, time.strftime("%Y-%m-%d %H:%M:%S") + "\t" + msg)


def pid_alive(pid):
    try:
        import ctypes
        h = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)        # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = ctypes.c_ulong()
        ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code))
        ctypes.windll.kernel32.CloseHandle(h)
        return code.value == 259                                          # STILL_ACTIVE
    except Exception:
        return False


def take_lock():
    if LOCK.exists():
        try:
            pid = int(LOCK.read_text().strip() or 0)
        except ValueError:
            pid = 0
        if pid and pid != os.getpid() and pid_alive(pid):
            return False
    atomic_write_text(LOCK, str(os.getpid()))
    return True


def online():
    try:
        requests.head("http://data.gdeltproject.org/gdeltv2/lastupdate.txt", headers=UA, timeout=20)
        return True
    except Exception:
        return False


def wait_online():
    while not online():
        time.sleep(60)


def reduce_file(raw: bytes, ts: pd.Timestamp) -> pd.DataFrame:
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        data = z.read(z.namelist()[0])
    if not data.strip():
        return pd.DataFrame()                               # an empty 15-minute file: no events (counted as done)
    df = pd.read_csv(io.BytesIO(data), sep="\t", header=None, usecols=list(COLS), dtype=str, quoting=3, on_bad_lines="skip")
    df.columns = [COLS[c] for c in sorted(COLS)]
    for c in ("quad", "gold", "mentions", "tone"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    parts = []
    for col, mp in (("a1", REGION_ACTOR), ("a2", REGION_ACTOR), ("geo", REGION_GEO)):
        r = df[col].map(mp)
        parts.append(df.assign(region=r)[r.notna()])
    x = pd.concat(parts).reset_index().drop_duplicates(["index", "region"])   # an event counts once per region
    if x.empty:
        return pd.DataFrame()
    g = x.groupby("region")
    out = pd.DataFrame({"n_events": g.size(), "n_conflict": g.quad.apply(lambda q: int((q >= 3).sum())),
                        "goldstein_mean": g.gold.mean(), "tone_mean": g.tone.mean(), "mentions": g.mentions.sum()}).reset_index()
    out["file_ts"] = ts
    out["first_known"] = ts + pd.Timedelta(minutes=15)
    return out


def read_done():
    if not DONE.exists():
        return set()
    return {l.strip() for l in DONE.read_text(errors="replace").splitlines() if len(l.strip()) == 14 and l.strip().isdigit()}


def read_bad():
    if not BAD.exists():
        return {}
    c = {}
    for l in BAD.read_text(errors="replace").splitlines():
        p = l.split("\t")
        if p and len(p[0]) == 14:
            c[p[0]] = c.get(p[0], 0) + 1
    return c


def flush(buf):
    frames = [a for _, a in buf if a is not None and len(a)]
    if frames:
        new = pd.concat(frames, ignore_index=True)
        for y, g in new.groupby(new.file_ts.dt.year):
            p = OUT / f"agg_{y}.parquet"
            if p.exists():
                g = pd.concat([pd.read_parquet(p), g], ignore_index=True)
            g = g.drop_duplicates(["file_ts", "region"], keep="last")
            bio = io.BytesIO(); g.to_parquet(bio, index=False)
            atomic_write_bytes(p, bio.getvalue())             # the data is on disk before its files are marked done
    for ts, _ in buf:
        append_line(DONE, ts)


def work(r):
    ts = pd.Timestamp(r.ts, tz="UTC")
    for attempt in range(3):
        try:
            resp = requests.get(r.url, headers=UA, timeout=120)
        except requests.RequestException:
            if not online():
                raise NoInternet()
            time.sleep(10)
            continue
        if resp.status_code != 200:
            time.sleep(10)
            continue
        if hashlib.md5(resp.content).hexdigest() != r.md5:
            return r.ts, None, "md5 mismatch"
        try:
            return r.ts, reduce_file(resp.content, ts), None
        except Exception as e:                              # a damaged or unreadable file never stops the whole job
            return r.ts, None, f"unreadable: {e!r}"[:200]
    return r.ts, None, "download failed 3 times"


def main(start, end):
    if not take_lock():
        print("another instance is running; exiting"); return
    try:
        wait_online()
        if not MASTER.exists() or time.time() - MASTER.stat().st_mtime > 7 * 86400:
            atomic_write_bytes(MASTER, requests.get("http://data.gdeltproject.org/gdeltv2/masterfilelist.txt", headers=UA, timeout=600).content)
        m = pd.read_csv(MASTER, sep=" ", header=None, names=["size", "md5", "url"], dtype=str, on_bad_lines="skip")
        m = m[m.url.str.contains(r"\.export\.CSV\.zip$", na=False)].copy()
        m["ts"] = m.url.str.extract(r"/(\d{14})\.")[0]
        m = m[(m.ts >= start + "000000") & (m.ts <= end + "235959")].sort_values("ts")
        while True:
            done, bad = read_done(), read_bad()
            todo = m[~m.ts.isin(done) & ~m.ts.map(lambda t: bad.get(t, 0) >= 3)]
            if todo.empty:
                atomic_write_text(OUT / "COMPLETE.json", json.dumps(dict(range=[start, end], files_in_range=len(m), processed=len(done & set(m.ts)),
                                  bad_files=sorted(t for t, n in bad.items() if n >= 3 and t in set(m.ts)),
                                  finished=time.strftime("%Y-%m-%d %H:%M:%S")), indent=1))
                print("complete"); return
            print(f"{len(todo)} files to process", flush=True)
            rows = list(todo.itertuples())
            with ThreadPoolExecutor(max_workers=WORKERS) as ex:
                for k in range(0, len(rows), 96):
                    batch, buf = rows[k:k + 96], []
                    try:
                        results = list(ex.map(work, batch))
                    except NoInternet:
                        log("internet lost; waiting"); wait_online(); log("internet back")
                        break                                              # restart the loop: nothing was marked done
                    for ts, agg, err in results:
                        if err:
                            append_line(BAD, ts + "\t" + err)            # counted per file; skipped after 3 failed passes
                            log(ts + "\t" + err)
                        else:
                            buf.append((ts, agg))
                    flush(buf)
    finally:
        try:
            if LOCK.exists() and LOCK.read_text().strip() == str(os.getpid()):
                LOCK.unlink()
        except Exception:
            pass


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
