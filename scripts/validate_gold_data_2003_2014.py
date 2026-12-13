"""Gold (XAU/USD) data validation before any use (owner rules 2026-11-20). Dukascopy 1-minute, 2015-2025 (2026 sealed,
not opened). Checks per year: completeness, timestamp order and duplicates, frozen-quote runs, spread distribution,
impossible minute jumps (bad ticks), and an independent cross-check of monthly average prices against the World Bank
Pink Sheet (official monthly gold average). Second source note: FXCM's free archive has no gold; LBMA refuses
automated access (403); FRED no longer carries LBMA gold."""
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
import requests

from engine.info.rawstore import store

GOLD = ROOT.parent / "MNQ-Futures-trading/xauusd-dukascopy-downloader/data/processed"
UA = {"User-Agent": "fx-research-collector/1.0"}
R = []
def rec(area, check, ok, detail):
    s = "PASS" if ok is True else ("WARN" if ok == "warn" else "FAIL")
    R.append(dict(area=area, check=check, status=s, detail=detail)); print(f"[{s:4s}] {area:6s} {check:48s} {detail}")

monthly = []
for y in range(2003, 2015):
    d = pd.read_parquet(GOLD / f"xauusd_m1_{y}.parquet")
    t = pd.to_datetime(d.timestamp, utc=True)
    rec(str(y), "rows / timestamps sorted / duplicates", t.is_monotonic_increasing and not t.duplicated().any(), f"{len(d):,} rows, {int(t.duplicated().sum())} duplicates")
    ny = t.dt.tz_convert("America/New_York")
    wk = ~((ny.dt.dayofweek == 5) | ((ny.dt.dayofweek == 4) & (ny.dt.hour >= 17)) | ((ny.dt.dayofweek == 6) & (ny.dt.hour < 18)))
    x = d[wk.values]
    same = (x.close.diff() == 0) & (x.high == x.low)
    run = same.groupby((~same).cumsum()).transform("sum")
    frozen = (run >= 30).mean()
    rec(str(y), "frozen-quote share (runs >= 30 identical minutes, market open)", "warn" if frozen > 0.05 else True, f"{frozen:.2%}")
    sp = x.spread
    rec(str(y), "spread sanity (median, p99 in USD)", bool(sp.median() < 1.0 and sp.quantile(.99) < 5), f"median {sp.median():.2f}, p99 {sp.quantile(.99):.2f}, max {sp.max():.1f}")
    r = np.log(x.close).diff().abs()
    big = int((r > 0.02).sum())
    rec(str(y), "minute jumps > 2% (bad-tick screen)", "warn" if big > 3 else True, f"{big} minutes; largest {r.max():.2%} at {x.timestamp.iloc[int(np.nanargmax(r.values))] if len(r) else ''}")
    mm = x.set_index(pd.to_datetime(x.timestamp, utc=True)).close.resample("MS").mean()
    monthly.append(mm)
M = pd.concat(monthly)
M.index = M.index.tz_localize(None).to_period("M")

u = "https://thedocs.worldbank.org/en/doc/18675f1d1639c7a34d463f59263ba0a2-0050012025/related/CMO-Historical-Data-Monthly.xlsx"
from engine.info.rawstore import last_entry, read as rread
class _R: pass
r = _R(); r.content = rread(last_entry("SRC-71", "worldbank_cmo_monthly.xlsx")["path"]); r.status_code = 200

W = pd.read_excel(io.BytesIO(r.content), sheet_name="Monthly Prices", header=None)
hdr = W.index[W.iloc[:, 0].astype(str).str.fullmatch(r"\d{4}M\d{2}")][0]
names = W.iloc[hdr - 2].astype(str).str.strip()   # the commodity name row sits a couple of rows above the data
col = [i for i, n in enumerate(names) if n.lower() == "gold"]
if not col:
    for k in range(1, 8):
        nm = W.iloc[hdr - k].astype(str).str.strip().str.lower()
        col = [i for i, n in enumerate(nm) if n == "gold"]
        if col:
            break
g = W.iloc[hdr:, [0, col[0]]].dropna()
g.columns = ["m", "wb"]
g["m"] = pd.PeriodIndex(g.m.str.replace("M", "-"), freq="M")
g = g.set_index("m").wb.astype(float)
J = pd.concat([M.rename("duk"), g], axis=1, join="inner").dropna()
J = J[(J.index >= pd.Period("2003-01", "M")) & (J.index <= pd.Period("2014-12", "M"))]
dev = (J.duk / J.wb - 1).abs()
rec("WB", "monthly mean vs World Bank gold monthly average (< 1%)", bool((dev < 0.01).all()),
    f"{len(J)} months; median |dev| {dev.median():.3%}; max {dev.max():.3%} in {dev.idxmax()}; corr of monthly changes {J.pct_change().corr().iloc[0,1]:.4f}")
pd.DataFrame(R).to_csv(ROOT / "reports/ledgers/DATA_VALIDATION_GOLD_2003_2014_2026-11-21.csv", index=False)
print("\nSummary:", pd.DataFrame(R).status.value_counts().to_dict())
