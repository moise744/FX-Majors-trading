"""FXI-45 per reports/PREREG_FXI_45_GOLD_OPTION_EXPIRY_PINNING.md. FX_YEARS=2015-2020."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import holidays
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from engine.gold_corpus import load_gold
from engine.movements import detector as D

Y0, Y1 = os.environ.get("FX_YEARS", "2015-2020").split("-")
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
b = load_gold(f"{Y0}-01-01", f"{Y1}-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < END
v = D.prepare(b); v = v[v.valid]
mid, sp = v.mid, v.spread
idx = mid.index
us = holidays.US(years=range(int(Y0), int(Y1) + 1))
bd = [d for d in pd.date_range(f"{Y0}-01-01", f"{Y1}-12-31", freq="B") if d.date() not in us]
bd = pd.DatetimeIndex(bd)
exp = set()
for (y, m), g in pd.Series(bd, index=bd).groupby([bd.year, bd.month]):
    exp.add(g.iloc[-4].date())


def at(d, hh, mm):
    t = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hh, minute=mm, tz="America/New_York").tz_convert("UTC")
    j = idx.searchsorted(t, side="right") - 1
    if j < 0 or t - idx[j] > pd.Timedelta(minutes=15):
        return np.nan, np.nan
    return mid.iloc[j], sp.iloc[j]


def dist(p, g):
    return abs(p - g * np.round(p / g)) / g


rows = []
for d in bd:
    p0, s0 = at(d, 9, 30); p1, s1 = at(d, 13, 30)
    if not (np.isfinite(p0) and np.isfinite(p1)):
        continue
    k = 25 * np.round(p0 / 25); side = np.sign(k - p0)
    net = (side * (p1 - p0) - s0 / 2 - s1 / 2 - 0.07) / p0 * 1e4 if side != 0 else np.nan
    rows.append(dict(d=d, year=d.year, exp=d.date() in exp, d0=dist(p0, 25), d1=dist(p1, 25), d0_50=dist(p0, 50), d1_50=dist(p1, 50), net=net))
X = pd.DataFrame(rows); X["dd"] = X.d1 - X.d0; X["dd50"] = X.d1_50 - X.d0_50
E, P = X[X.exp], X[~X.exp]
p1 = stats.ttest_ind(E.dd, P.dd, equal_var=False, alternative="less").pvalue
p2 = stats.ttest_ind(E.d1, P.d1, equal_var=False, alternative="less").pvalue
h = multipletests([p1, p2], method="holm")[1]
yd = E.groupby("year").dd.mean() - P.groupby("year").dd.mean()
gate = yd.iloc[-2:].sum() < 0
ok = h[0] < .05 and h[1] < .05 and (yd < 0).sum() >= 4 and gate
print(f"years {Y0}-{Y1}; expiry days {len(E)}, placebo days {len(P)}")
print(f"T1 dD expiry {E.dd.mean():+.4f} vs placebo {P.dd.mean():+.4f}: p {p1:.4f} Holm {h[0]:.4f} | by year {yd.round(3).to_dict()} neg {(yd<0).sum()}/6 gate {gate}")
print(f"T2 D(13:30) expiry {E.d1.mean():.4f} vs placebo {P.d1.mean():.4f}: p {p2:.4f} Holm {h[1]:.4f}")
print(f"RESULT: {'PASS' if ok else 'FAIL'}")
print(f"$50 grid (descriptive): dD expiry {E.dd50.mean():+.4f} vs {P.dd50.mean():+.4f}, p {stats.ttest_ind(E.dd50, P.dd50, equal_var=False, alternative='less').pvalue:.3f}")
print(f"trade toward nearest $25 strike 09:30->13:30: expiry net {E.net.mean():+.2f} bp (win {(E.net>0).mean():.0%}) vs placebo days {P.net.mean():+.2f} bp")
