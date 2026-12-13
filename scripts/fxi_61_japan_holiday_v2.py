"""FXI-61 V2 per reports/PREREG_FXI_61_JAPAN_HOLIDAY_MORNING_V2.md. FX_PRICE_SOURCE=fxcm for the second source."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from engine.corpus import load_range
if os.environ.get("FX_PRICE_SOURCE") == "fxcm":
    from engine.second_source import load_fxcm as load_range
from engine.gotobi import gotobi_days
from engine.movements import detector as D

b = load_range("USDJPY", "2024-01-01", "2025-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < pd.Timestamp("2026-01-01", tz="UTC")
v = D.prepare(b); v = v[v.valid]; m = v.mid; idx = m.index
got, jp = gotobi_days("2024-01-01", "2025-12-31"); got = {g.date() for g in got}


def lev(d, hh, mm):
    t = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hh, minute=mm, tz="Asia/Tokyo").tz_convert("UTC")
    j = idx.searchsorted(t, side="left")       # first valid minute at/after t, within 20 minutes
    return m.iloc[j] if j < len(idx) and idx[j] - t <= pd.Timedelta(minutes=20) else np.nan


rows = []
for d in pd.date_range("2024-01-02", "2025-12-31", freq="B"):
    a, z = lev(d, 7, 0), lev(d, 9, 55)
    if np.isfinite([a, z]).all():
        g = "HOL" if d.date() in jp else ("GOTO" if d.date() in got else "ORD")
        rows.append(dict(d=d, year=d.year, g=g, r=np.log(z / a) * 1e4))
X = pd.DataFrame(rows)
H, G, O = (X[X.g == k].r for k in ("HOL", "GOTO", "ORD"))
p1 = stats.ttest_ind(H, G, equal_var=False, alternative="less").pvalue
p2 = stats.ttest_ind(H, O, equal_var=False).pvalue
print(f"source {os.environ.get('FX_PRICE_SOURCE','dukascopy')}: HOL {H.mean():+.2f} bp (n {len(H)}) | GOTO {G.mean():+.2f} (n {len(G)}) | ORD {O.mean():+.2f} (n {len(O)})")
print(f"T1 HOL < GOTO: p {p1:.4f} | HOL vs ORD two-sided p {p2:.3f} -> {'mechanism SUPPORTED' if p1 < .05 and H.mean() <= O.mean() else 'mechanism NOT SHOWN'}")
print("by year:", X.groupby(['year', 'g']).r.mean().unstack().round(2).to_dict('index'))
pp = stats.ttest_ind(H, O, equal_var=False, alternative="less").pvalue
yd = X[X.g == "HOL"].groupby("year").r.mean() - X[X.g == "ORD"].groupby("year").r.mean()
c = 1.4
print(f"FXI-61 PRIMARY: HOL {H.mean():+.2f} vs ORD {O.mean():+.2f}, one-sided p {pp:.4f}; HOL-ORD by year {yd.round(2).to_dict()} -> {'PASS' if pp < .05 and H.mean() < 0 and (yd < 0).sum() >= 2 and len(yd) == 2 else 'FAIL'}; short trade net {(-H - c).mean():+.2f} bp (win {((-H - c) > 0).mean():.0%})")
