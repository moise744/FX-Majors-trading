"""FXENG-4 (engineering, descriptive; no selection): the "Tokyo fix calendar" as ONE rule built only from already-frozen pieces:
gotobi days -> long USDJPY 07:00 -> 09:55 JST (F1 / FXI-20 rule), Japanese weekday holidays -> short (F10 / FXI-60 rule).
Real Dukascopy bid/ask at entry and exit + $7/lot commission (0.70 bp). 2015-2025 year by year. Money on a $10,000 position.
Pre-holiday days (FXI-63, not shown) are NOT included."""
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


def at(d, hh, mm):
    t = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hh, minute=mm, tz="Asia/Tokyo").tz_convert("UTC")
    j = idx.searchsorted(t, side="left")
    return v.iloc[j] if j < len(idx) and idx[j] - t <= pd.Timedelta(minutes=20) else None


rows = []
for d in pd.date_range("2015-01-01", "2025-12-31", freq="B"):
    side = -1 if d.date() in jp else (1 if d.date() in got else 0)
    if side == 0:
        continue
    a, z = at(d, 7, 0), at(d, 9, 55)
    if a is None or z is None or not np.isfinite([a.spread, z.spread]).all():
        continue
    if side == 1:
        e, x = a.close + a.spread, z.close; net = (x - e) / e * 1e4 - 0.70
    else:
        e, x = a.close, z.close + z.spread; net = (e - x) / e * 1e4 - 0.70
    rows.append(dict(d=d, year=d.year, kind="GOTOBI long" if side == 1 else "HOLIDAY short", net=net))
X = pd.DataFrame(rows)
X["usd"] = X.net / 1e4 * 10000
per = pd.cut(X.year, [2014, 2020, 2023, 2025], labels=["2015-20 (discovery)", "2021-23 (V1)", "2024-25 (V2)"])
print(f"trades {len(X)} ({len(X)/11:.0f}/yr): mean net {X.net.mean():+.2f} bp, win {(X.net>0).mean():.0%}")
print("by part:", X.groupby("kind").net.agg(["count", "mean"]).round(2).to_dict("index"))
print("by period:", X.groupby(per, observed=True).net.agg(["count", "mean"]).round(2).to_dict("index"))
y = X.groupby("year").usd.sum()
print("money per year on a $10,000 position:", y.round(0).to_dict(), f"| total ${y.sum():+.0f}, positive years {(y>0).sum()}/11")
eq = X.usd.cumsum(); print(f"max drawdown ${(eq-eq.cummax()).min():+.0f}; with 10:1 leverage ($100k position) multiply by 10")
