"""Global Dairy Trade event history (price index level and % change per event) from the public results store the GDT site
reads (s3 www-production.globaldairytrade.info/results/<event GUID>/price_indices_twelve_events.json). Walks backwards
event file by event file to before 2015. Restart-safe: files already in the raw store are read, not re-fetched; stops at
network errors and resumes next run. Generic client name, 1.5 s between requests.
Note (lesson D11): EventDate always shows 12:00:00, i.e. a DATE; the results' publication time must come from the
GDT calendar/rules, never from this field."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import requests

from engine.info.rawstore import last_entry, read, store

UA = {"User-Agent": "fx-research-collector/1.0"}
B = "https://s3.amazonaws.com/www-production.globaldairytrade.info/results"


def get_json(gid):
    name = f"gdt_price_indices_{gid}.json"
    e = last_entry("SRC-58", name)
    if e and e.get("path"):
        return json.loads(read(e["path"]))
    u = f"{B}/{gid}/price_indices_twelve_events.json"
    r = requests.get(u, headers=UA, timeout=60)
    store("SRC-58", name, r.content if r.status_code == 200 else None, u, r.status_code)
    time.sleep(1.5)
    if r.status_code != 200:
        raise RuntimeError(f"HTTP {r.status_code} for {gid}")
    return r.json()


latest = requests.get(B + "/latest.json", headers=UA, timeout=30).json()["latestEvent"]
rows, gid, seen = {}, latest, set()
try:
    while gid not in seen:
        seen.add(gid)
        ev = get_json(gid)["PriceIndicesTwelveMonths"]["Events"]["EventDetails"]
        for e in ev:
            rows[e["EventGUID"]] = e
        old = min(ev, key=lambda e: float(e["EventNumber"]))
        if pd.to_datetime(old["EventDate"]) < pd.Timestamp("2014-06-01"):
            break
        gid = old["EventGUID"]
except Exception as ex:
    print("stopped (will resume next run):", ex)
G = pd.DataFrame(rows.values())
G["n"] = G.EventNumber.astype(float)
G = G.sort_values("n")
G.to_csv("data/events/gdt_events.csv", index=False)
print(f"{len(G)} events {G.EventDate.iloc[0]} -> {G.EventDate.iloc[-1]}; numbers {G.n.min():.0f}-{G.n.max():.0f}; "
      f"gaps in numbering: {int((G.n.diff().dropna() > 1).sum())}")
