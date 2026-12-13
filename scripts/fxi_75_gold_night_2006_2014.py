"""FXI-75 per reports/PREREG_FXI_75_GOLD_NIGHT_EFFECT_2006_2014.md (independent era 2006-2014; T = ASIA+EUROPE-NY)."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import norm
from statsmodels.stats.multitest import multipletests

from engine.gold_corpus import load_gold
from engine.movements import detector as D

Y0, Y1 = os.environ.get("FX_YEARS", "2006-2014").split("-")
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
b = load_gold(f"{Y0}-01-01", f"{Y1}-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < END
v = D.prepare(b); v = v[v.valid]
mid, sp = v.mid, v.spread; idx = mid.index


def at(d, hh, mm):
    t = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hh, minute=mm, tz="America/New_York").tz_convert("UTC")
    j = idx.searchsorted(t, side="right") - 1
    if j < 0 or t - idx[j] > pd.Timedelta(minutes=15):
        return np.nan, np.nan
    return mid.iloc[j], sp.iloc[j]


rows = []
for d in pd.date_range(f"{Y0}-01-05", f"{Y1}-12-31", freq="B"):  # FXI-75
    prev = d - pd.Timedelta(days=3 if d.dayofweek == 0 else 1)
    a0, s0 = at(prev, 18, 0); a1, s1 = at(d, 3, 0); n0, _ = at(d, 8, 20); n1, _ = at(d, 17, 0); c0, _ = at(prev, 17, 0)
    if not all(np.isfinite([a0, a1, n0, n1, c0])):
        continue
    rows.append(dict(d=d, year=d.year, asia=np.log(a1 / a0) * 1e4, eu=np.log(n0 / a1) * 1e4, ny=np.log(n1 / n0) * 1e4, day=np.log(n1 / c0) * 1e4,
                     cost=(s0 / 2 + s1 / 2 + 0.07) / a0 * 1e4))
X = pd.DataFrame(rows).set_index("d")


def nw(x, lags=5):
    m = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags}); return float(norm.sf(m.params[0] / m.bse[0])), m.params[0] / m.bse[0]


dif = X.asia + X.eu - X.ny
p1, t1 = nw(dif)
tr = X.asia - X.cost
ex = tr - 9 / 23 * X.day
p2, t2 = nw(ex)
h = multipletests([p1, p2], method="holm")[1]
yd = dif.groupby(X.year).mean()
ok = p1 < .05 and (yd > 0).sum() >= 6
print(f"years {Y0}-{Y1}; days {len(X)}")
for c in ("asia", "eu", "ny", "day"):
    print(f"  {c}: {X[c].mean():+.2f} bp/day ({X[c].mean()*252/100:+.1f}%/yr), by year {X.groupby('year')[c].mean().round(2).to_dict()}")
print(f"T (ASIA+EUROPE)-NY {dif.mean():+.2f} bp/day (t {t1:+.2f}) p {p1:.4f} Holm {h[0]:.4f} | by year {yd.round(2).to_dict()}")
print(f"T2 long-Asia trade net {tr.mean():+.2f} bp/day (cost {X.cost.mean():.2f}), excess vs time-scaled hold {ex.mean():+.2f} (t {t2:+.2f}) p {p2:.4f} Holm {h[1]:.4f}")
print(f"short-NY trade net (descriptive) {(-X.ny - X.cost).mean():+.2f} bp/day")
print(f"RESULT: {'PASS' if ok else 'FAIL'}")
