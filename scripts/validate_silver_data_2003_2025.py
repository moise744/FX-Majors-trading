"""Silver (XAG/USD) data validation before use (owner rule 2026-11-20; PREREG_FXI_33 gate). Dukascopy 1-minute 2015-2025
(2026 not downloaded). Per year: rows, sorted, duplicates, frozen share, spreads, minute jumps > 3%. Cross-check: monthly
means vs the World Bank Pink Sheet silver monthly average (stored copy SRC-71, 2026-11-20). Join check: the 2018 file
(old download) vs the 2019 file (new download, 2026-11-21) around the year boundary, against gold's same move."""
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd

from engine.gold_corpus import GOLD_DIR, load_gold, load_metal
from engine.info.rawstore import last_entry, read

R = []
def rec(area, check, ok, detail):
    s = "PASS" if ok is True else ("WARN" if ok == "warn" else "FAIL")
    R.append(dict(area=area, check=check, status=s, detail=detail)); print(f"[{s:4s}] {area:6s} {check:52s} {detail}")

monthly = []
for y in range(2003, 2026):
    p = GOLD_DIR / f"xagusd_m1_{y}.parquet"
    if not p.exists():
        rec(str(y), "file present", False, str(p)); continue
    d = pd.read_parquet(p)
    t = pd.to_datetime(d.timestamp, utc=True)
    rec(str(y), "rows / sorted / duplicates", bool(t.is_monotonic_increasing and not t.duplicated().any()), f"{len(d):,} rows, {int(t.duplicated().sum())} duplicates")
    ny = t.dt.tz_convert("America/New_York")
    wk = ~((ny.dt.dayofweek == 5) | ((ny.dt.dayofweek == 4) & (ny.dt.hour >= 17)) | ((ny.dt.dayofweek == 6) & (ny.dt.hour < 18)))
    x = d[wk.values]
    same = (x.close.diff() == 0) & (x.high == x.low)
    run = same.groupby((~same).cumsum()).transform("sum")
    frozen = (run >= 30).mean()
    rec(str(y), "frozen share (runs >= 30 identical minutes, open)", "warn" if frozen > 0.05 else True, f"{frozen:.2%}")
    sp = x.spread
    rec(str(y), "spread sanity (median < $0.06, p99 < $0.30)", bool(sp.median() < 0.06 and sp.quantile(.99) < 0.30), f"median {sp.median():.3f}, p99 {sp.quantile(.99):.3f}, max {sp.max():.2f}")
    r = np.log(x.close).diff().abs()
    big = r[r > 0.03]
    rec(str(y), "minute jumps > 3% (bad-tick screen)", "warn" if len(big) > 3 else True,
        f"{len(big)} minutes: " + ", ".join(f"{x.timestamp.loc[i]} {r.loc[i]:.1%}" for i in big.index[:5]))
    monthly.append(x.set_index(pd.to_datetime(x.timestamp, utc=True)).close.resample("MS").mean())
M = pd.concat(monthly); M.index = M.index.tz_localize(None).to_period("M")

raw = read(last_entry("SRC-71", "worldbank_cmo_monthly.xlsx")["path"])
W = pd.read_excel(io.BytesIO(raw), sheet_name="Monthly Prices", header=None)
hdr = W.index[W.iloc[:, 0].astype(str).str.fullmatch(r"\d{4}M\d{2}")][0]
col = []
for k in range(1, 8):
    nm = W.iloc[hdr - k].astype(str).str.strip().str.lower()
    col = [i for i, n in enumerate(nm) if n == "silver"]
    if col:
        break
g = W.iloc[hdr:, [0, col[0]]].dropna(); g.columns = ["m", "wb"]
g["m"] = pd.PeriodIndex(g.m.str.replace("M", "-"), freq="M"); g = g.set_index("m").wb.astype(float)
J = pd.concat([M.rename("duk"), g], axis=1, join="inner").dropna()
J = J[(J.index >= pd.Period("2003-01", "M")) & (J.index <= pd.Period("2025-12", "M"))]
dev = (J.duk / J.wb - 1).abs()
rec("WB", "monthly mean vs World Bank silver (median < 0.5%, max < 2%)", bool(dev.median() < 0.005 and dev.max() < 0.02),
    f"{len(J)} months; median |dev| {dev.median():.3%}; max {dev.max():.3%} in {dev.idxmax()}; corr of changes {J.pct_change().corr().iloc[0,1]:.4f}")

# join check: last valid close of 2018 vs first valid close of 2019, compared with gold
s = load_metal("xagusd", "2018-12-20", "2019-01-10"); gd = load_gold("2018-12-20", "2019-01-10")
def edge(b):
    a = b[(b.index < "2019-01-01") & (b.high > b.low)].close.iloc[-1]; z = b[(b.index >= "2019-01-01") & (b.high > b.low)].close.iloc[0]
    return np.log(z / a)
js, jg = edge(s), edge(gd)
rec("JOIN", "2018->2019 silver jump vs gold (|diff| < 1.5%)", bool(abs(js - jg) < 0.015), f"silver {js:+.2%}, gold {jg:+.2%}")
pd.DataFrame(R).to_csv(ROOT / "reports/ledgers/DATA_VALIDATION_SILVER_2003_2025_2026-11-21.csv", index=False)
print("\nSummary:", pd.DataFrame(R).status.value_counts().to_dict())
