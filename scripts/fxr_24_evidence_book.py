"""FXR-24 per reports/PREREG_FXR_24_EVIDENCE_BOOK.md (descriptive engineering)."""
import sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from engine.corpus import load_range
from engine.gotobi import gotobi_days
from engine.movements import detector as D

U = 15.0
# 1 silver
S = pd.read_csv(ROOT / "reports/phase4/fxeng_6_gld_premium_silver_engineering_trades.csv", parse_dates=["d"])
sd_s = S[S.d < "2020-01-01"].net.std(); S["unit"] = S.net / sd_s; S["t"] = S.d + pd.Timedelta(days=7)
# 2 ODM1-T
O = pd.DataFrame([r for r in json.load(open(r"C:\Users\USER\Desktop\MNQ-Futures-trading\reports\odm1t_calendar.json")) if "R" in r])
O["t"] = pd.to_datetime(O["date"]); O["unit"] = O.R
# 3 Japan holiday
b = load_range("USDJPY", "2015-01-01", "2025-12-31"); b = b[~b.index.duplicated()]
v = D.prepare(b); v = v[v.valid]; idx = v.index
_, jp = gotobi_days("2015-01-01", "2025-12-31")
def at(d, hh, mm):
    t = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hh, minute=mm, tz="Asia/Tokyo").tz_convert("UTC")
    j = idx.searchsorted(t)
    if j < len(idx) and idx[j] - t <= pd.Timedelta(minutes=20): return v.mid.iloc[j], v.spread.iloc[j]
    return np.nan, np.nan
rows = []
for d in pd.date_range("2015-01-05", "2025-12-31", freq="B"):
    if d.date() not in jp: continue
    (a, sa), (z, sz) = at(d, 7, 0), at(d, 9, 55)
    if not np.isfinite([a, z]).all(): continue
    sa = sa if np.isfinite(sa) else 0.02; sz = sz if np.isfinite(sz) else 0.02
    rows.append(dict(t=d, net=-np.log(z / a) * 1e4 - (sa / 2 / a + sz / 2 / z) * 1e4 - 0.70, sp_bp=sa / a * 1e4))
J = pd.DataFrame(rows); sd_j = J[J.t < "2020-01-01"].net.std(); J["unit"] = J.net / sd_j
print(f"unit sd: silver {sd_s:.1f} bp, Japan {sd_j:.1f} bp, ODM1-T R sd {O.R.std():.2f}; Japan entry spread median {J.sp_bp.median():.2f} bp (n {len(J)})")
print(f"Japan net bp per trade 2015-19 {J[J.t<'2020'].net.mean():+.2f}, 2020-25 {J[J.t>='2020'].net.mean():+.2f}")

lo, hi = pd.Timestamp("2020-07-01"), pd.Timestamp("2025-12-31")
comp = {"silver": S, "MNQ-open": O, "Japan-hol": J}
M = {}
for k, X in comp.items():
    X = X[(X.t >= lo) & (X.t <= hi)]
    M[k] = (X.set_index("t").unit * U).resample("ME").sum()
    print(f"{k:10s} trades/yr {len(X)/5.5:5.1f}  mean {X.unit.mean():+.3f} units  $/yr {X.unit.sum()*U/5.5:+7.0f}")
Mo = pd.DataFrame(M).fillna(0); Mo["BOOK"] = Mo.sum(axis=1)
print("\nmonthly P&L correlations:\n", Mo.drop(columns="BOOK").corr().round(2))
def stats_(s):
    eq = s.cumsum(); dd = (eq - eq.cummax()).min()
    return dict(total=s.sum(), per_yr=s.sum() / 5.5, win_m=(s > 0).mean(), lose_m=(s < 0).mean(), worst_m=s.min(), best_m=s.max(),
                maxDD=dd, sharpe_m=s.mean() / s.std() * np.sqrt(12), profit_to_DD=s.sum() / -dd if dd < 0 else np.nan)
T = pd.DataFrame({k: stats_(Mo[k]) for k in Mo}).T
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 20); print("\n$ at $15 per unit risk, Jul 2020 - Dec 2025:\n", T.round(2))
print("\nby year ($):\n", Mo.groupby(Mo.index.year).sum().round(0))
