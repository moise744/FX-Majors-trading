"""FXENG-3 (engineering, descriptive): real Dukascopy spreads at 07:00 and 09:55 JST on Japanese weekday holidays vs ordinary days,
and the FXI-60 short trade re-priced at the actual bid/ask (sell at the bid at 07:00, buy at the ask at 09:55) + $7 commission (0.70 bp).
2015-2025 (all three periods; the rule is frozen, nothing is selected here)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from engine.corpus import load_range
from engine.gotobi import gotobi_days
from engine.movements import detector as D

b = load_range("USDJPY", "2015-01-01", "2025-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < pd.Timestamp("2026-01-01", tz="UTC")
v = D.prepare(b); v = v[v.valid]; idx = v.index
got, jp = gotobi_days("2015-01-01", "2025-12-31"); got = {g.date() for g in got}


def row(d, hh, mm):
    t = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hh, minute=mm, tz="Asia/Tokyo").tz_convert("UTC")
    j = idx.searchsorted(t, side="left")
    return v.iloc[j] if j < len(idx) and idx[j] - t <= pd.Timedelta(minutes=20) else None


R = []
for d in pd.date_range("2015-01-05", "2025-12-31", freq="B"):
    a, z = row(d, 7, 0), row(d, 9, 55)
    if a is None or z is None or not np.isfinite([a.spread, z.spread]).all():
        continue
    g = "HOL" if d.date() in jp else ("GOTO" if d.date() in got else "ORD")
    bid0, ask1 = a.close, z.close + z.spread
    R.append(dict(d=d, year=d.year, g=g, sp0=a.spread / a.mid * 1e4, sp1=z.spread / z.mid * 1e4,
                  mid=np.log(z.mid / a.mid) * 1e4, net=(bid0 - ask1) / bid0 * 1e4 - 0.70))
X = pd.DataFrame(R)
print("spread at 07:00 JST (bp): median by group", X.groupby("g").sp0.median().round(2).to_dict(), "| p90", X.groupby("g").sp0.quantile(.9).round(2).to_dict())
print("spread at 09:55 JST (bp): median by group", X.groupby("g").sp1.median().round(2).to_dict())
H = X[X.g == "HOL"]
per = pd.cut(H.year, [2014, 2020, 2023, 2025], labels=["2015-20", "2021-23", "2024-25"])
print("HOL short trade at real bid/ask + commission: by period", H.groupby(per, observed=True).net.agg(["count", "mean"]).round(2).to_dict("index"))
print(f"all HOL {len(H)}: mean net {H.net.mean():+.2f} bp, median {H.net.median():+.2f}, win {(H.net>0).mean():.0%}; mid move {H.mid.mean():+.2f}; implied cost {(-H.mid - H.net).mean():.2f} bp")
print("per year net:", H.groupby("year").net.mean().round(1).to_dict())
