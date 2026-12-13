"""Validate engine/info/us_schedule.py on 2024 against the owned investing.com calendar (high importance + FOMC).
Prints per-event recall (calendar entries reproduced: same day, time within 15 min) and the key metric: agreement of the
FXI-7b exclusion flag (any high item within [t - 2 h, t + 1 h]) over every 15-minute time in 2024."""
import io
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
import requests

from engine.info import us_schedule as U
from engine.info.rawstore import last_entry, read, store

UA = {"User-Agent": "fx-research-collector/1.0"}
YEAR = int(sys.argv[1]) if len(sys.argv) > 1 else 2024


def raw(name, url):
    e = last_entry("SRC-9" if "alfred" in name else "SRC-10", name)
    if e and e.get("path"):
        return read(e["path"])
    r = requests.get(url, headers=UA, timeout=60); time.sleep(1.5)
    store("SRC-9" if "alfred" in name else "SRC-10", name, r.content, url, r.status_code)
    return r.content


def build(year):
    xl = {rid: raw(f"alfred_release_dates_rid{rid}.xlsx", f"https://alfred.stlouisfed.org/release/downloaddates?rid={rid}&ff=xlsx") for rid in U.ALFRED}
    ev = U.alfred_events(xl, year)
    ev.update(U.rule_events(year))
    claims = pd.to_datetime(pd.read_parquet(ROOT / "data/items/us_claims.parquet").first_known, utc=True)
    auctions = pd.read_csv(ROOT.parent / "MNQ-Futures-trading/data/treasury_auctions/coupon_auctions_2011_2025.csv")
    cb = pd.read_parquet(ROOT / "data/items/cb_decisions.parquet")
    fomc = pd.to_datetime(cb[cb.source == "FOMC decision"].first_known, utc=True)
    sp = pd.DataFrame([x for x in json.loads(raw("fed_speech_index.json", "https://www.federalreserve.gov/json/ne-speeches.json").decode("utf-8-sig")) if "d" in x])
    sp["t"] = pd.to_datetime(sp.d, format="mixed")
    tj = json.loads(raw("fed_testimony_index.json", "https://www.federalreserve.gov/json/ne-testimony.json").decode("utf-8-sig"))
    ev.update(U.owned_events(year, claims, auctions, fomc, sp, tj))
    return ev


if __name__ == "__main__":
    ev = build(YEAR)
    E = pd.read_csv(ROOT.parent / "MNQ-Futures-trading/data/econ_calendar/Economic_calendar_US.csv")
    E = E[(E.importance == "high") & E.time.str.match(r"^\d\d:\d\d$", na=False)].copy()
    E["t"] = pd.to_datetime(E.date + " " + E.time, format="%d/%m/%Y %H:%M").dt.tz_localize("Etc/GMT-1").dt.tz_convert("UTC")
    E = E[E.t.dt.tz_convert(U.NY).dt.year == YEAR]
    E["ev"] = E.event.str.replace(r"\s+\(\w{3}\)\s*$", "", regex=True).str.strip()
    allrec = pd.DatetimeIndex(sorted(set(np.concatenate([v.asi8 for v in ev.values()]))), tz="UTC")
    tol = pd.Timedelta(minutes=15)
    pos = np.searchsorted(allrec.asi8, E.t.values.astype("datetime64[ns]").astype(np.int64))
    def hit(t, p):
        c = [allrec[k] for k in (p - 1, p) if 0 <= k < len(allrec)]
        return any(abs(x - t) <= tol for x in c)
    E["hit"] = [hit(t, p) for t, p in zip(E.t, pos)]
    print(f"{YEAR}: calendar high items {len(E)}, reconstructed items {len(allrec)}")
    print(E.groupby("ev").hit.agg(["size", "mean"]).sort_values("mean").round(2).to_string())
    # exclusion-flag agreement over a 15-minute grid (weekdays)
    cal = np.sort(np.concatenate([E.t.values.astype("datetime64[ns]").astype(np.int64),
                                  pd.DatetimeIndex(ev["FOMC decision"]).asi8]))
    rec = np.sort(allrec.asi8)
    g = pd.date_range(f"{YEAR}-01-01", f"{YEAR}-12-31 23:45", freq="15min", tz="UTC")
    g = g[g.tz_convert(U.NY).dayofweek < 5]
    MIN = 60 * 10**9
    def flag(arr):
        p = np.searchsorted(arr, g.asi8 - 120 * MIN)
        return (p < len(arr)) & (arr[np.clip(p, 0, len(arr) - 1)] <= g.asi8 + 60 * MIN)
    fc, fr = flag(cal), flag(rec)
    print(f"exclusion flag over {len(g)} weekday 15-min times: agreement {np.mean(fc == fr):.4f}; "
          f"calendar-only {np.mean(fc & ~fr):.4f}; reconstruction-only {np.mean(fr & ~fc):.4f}; excluded share cal {fc.mean():.3f} rec {fr.mean():.3f}")
