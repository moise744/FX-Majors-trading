"""FXI-47 per reports/PREREG_FXI_47_DAILY_LONDON_FIX_REVERSAL.md. FX_YEARS=2015-2020; FX_PRICE_SOURCE=fxcm."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from scipy.stats import norm
from statsmodels.stats.multitest import multipletests

from engine.corpus import load_range
from engine.movements import detector as D

SRC = os.environ.get("FX_PRICE_SOURCE", "dukascopy")
if SRC == "fxcm":
    from engine.second_source import load_fxcm as load_range
Y0, Y1 = os.environ.get("FX_YEARS", "2015-2020").split("-")
LOAD0 = f"{Y0}-01-01" if Y0 == "2015" else f"{int(Y0) - 1}-10-01"
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
COMM = {"EURUSD": 0.61, "GBPUSD": 0.52, "AUDUSD": 0.93, "NZDUSD": 1.08, "USDJPY": 0.70, "USDCHF": 0.70, "USDCAD": 0.70}
bd = pd.date_range(LOAD0, f"{Y1}-12-31", freq="B")
excl = set()
for _, g in pd.Series(bd, index=bd).groupby([bd.year, bd.month]):
    excl |= {g.iloc[-1].date(), g.iloc[-2].date(), g.iloc[0].date()}
days = [d for d in bd if d.date() not in excl]


def lev(s, idx, d, hh, mm):
    t = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hh, minute=mm, tz="Europe/London").tz_convert("UTC")
    j = idx.searchsorted(t, side="right") - 1
    return s.iloc[j] if j >= 0 and t - idx[j] <= pd.Timedelta(minutes=5) else np.nan


rows = []
for p, cbp in COMM.items():
    b = load_range(p, LOAD0, f"{Y1}-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b); v = v[v.valid]
    mid, bid, ask = np.log(v.mid), v.close, v.close + v.spread; idx = v.index
    for d in days:
        a, b0, c, e = (lev(mid, idx, d, *x) for x in ((15, 30), (15, 57), (16, 3), (17, 0)))
        if not np.isfinite([a, b0, c, e]).all():
            continue
        pre, post = (b0 - a) * 1e4, (e - c) * 1e4
        s = np.sign(pre)
        if s > 0:   # fade: sell at bid 16:03, buy at ask 17:00
            x0, x1 = lev(bid, idx, d, 16, 3), lev(ask, idx, d, 17, 0); net = (x0 - x1) / x0 * 1e4 - cbp
        else:
            x0, x1 = lev(ask, idx, d, 16, 3), lev(bid, idx, d, 17, 0); net = (x1 - x0) / x0 * 1e4 - cbp
        rows.append(dict(pair=p, d=d, pre=pre, rev=-s * post, net=net))
X = pd.DataFrame(rows)
X["apre"] = X.pre.abs()
X = X.sort_values(["pair", "d"])
X["q_hi"] = X.groupby("pair").apre.transform(lambda s: s.rolling(60, min_periods=40).quantile(2 / 3).shift(1))
X["q_lo"] = X.groupby("pair").apre.transform(lambda s: s.rolling(60, min_periods=40).quantile(1 / 3).shift(1))
X = X[X.d >= f"{Y0}-01-01"]
R = X.groupby("d").rev.mean()
m = sm.OLS(R.values, np.ones(len(R))).fit(cov_type="HAC", cov_kwds={"maxlags": 5}); p1 = float(norm.sf(m.params[0] / m.bse[0]))
top, bot = X[X.apre > X.q_hi], X[X.apre < X.q_lo]
p2 = stats.ttest_ind(top.rev, bot.rev, equal_var=False, alternative="greater").pvalue
h = multipletests([p1, p2], method="holm")[1]
yr = R.groupby(R.index.year).mean()
V1 = Y0 != "2015"
ok = h[0] < .05 and h[1] < .05 and (yr > 0).sum() >= (2 if V1 else 4) and (V1 or yr.iloc[-2:].sum() > 0)
print(f"source {SRC}, years {Y0}-{Y1}; day-pairs {len(X)}, days {len(R)}")
print(f"T1 mean reversal {R.mean():+.3f} bp/day-pair (t {m.params[0]/m.bse[0]:+.2f}) p {p1:.4f} Holm {h[0]:.4f} | by year {yr.round(3).to_dict()}")
print(f"T2 top-tercile |pre| reversal {top.rev.mean():+.3f} (n {len(top)}) vs bottom {bot.rev.mean():+.3f} (n {len(bot)}): p {p2:.4f} Holm {h[1]:.4f}")
print(f"RESULT: {'PASS' if ok else 'FAIL'}")
print(f"trade fade top-tercile: net {top.net.mean():+.2f} bp (win {(top.net>0).mean():.0%}); per pair net {top.groupby('pair').net.mean().round(2).to_dict()}")
print(f"per pair mean reversal (all): {X.groupby('pair').rev.mean().round(2).to_dict()}; mean |pre| {X.apre.mean():.2f} bp")
