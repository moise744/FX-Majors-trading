"""FXI-27 per reports/PREREG_FXI_27_NEIGHBOUR_CROSSES.md. Discovery 2015-2020 ONLY by default (FX_YEARS for later)."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

from engine.corpus import load_range
SRC = os.environ.get("FX_PRICE_SOURCE", "dukascopy")
if SRC == "fxcm":
    from engine.second_source import load_fxcm as load_range
from engine.movements import detector as D

Y0, Y1 = os.environ.get("FX_YEARS", "2015-2020").split("-")
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
CROSS = {"AUDNZD": ("AUDUSD", "NZDUSD", 2.6), "EURGBP": ("EURUSD", "GBPUSD", 1.2)}   # round-trip cost in pips (assumption)
rng = np.random.default_rng(20261136)


def daily(pair):
    b = load_range(pair, f"{int(Y0) - 1 if int(Y0) > 2015 else Y0}-01-01", f"{Y1}-12-31")   # one prior year as z warm-up only; b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b); v = v[v.valid]
    L = v.groupby("fxday").tail(1).set_index("fxday").mid
    L.index = pd.to_datetime(L.index)
    return L


res = []
for name, (a, b, cost_pips) in CROSS.items():
    x = np.log(daily(a) / daily(b)).dropna()
    mu = x.rolling(120, min_periods=120).mean(); sd = x.rolling(120, min_periods=120).std()
    z = (x - mu) / sd
    F = x.shift(-20) - x
    df = pd.DataFrame({"x": x, "z": z, "F20": F}).dropna()
    df = df[(df.index >= f"{Y0}-01-01") & (df.index <= f"{Y1}-12-31")]
    df["year"] = df.index.year
    m = sm.OLS(df.F20.values, sm.add_constant(df.z.values)).fit(cov_type="HAC", cov_kwds={"maxlags": 20})
    from scipy.stats import norm
    p = norm.cdf(m.tvalues[1])
    yr = {y: sm.OLS(g.F20.values, sm.add_constant(g.z.values)).fit().params[1] for y, g in df.groupby("year")}
    # trade simulation
    level = np.exp(x)
    pip = 1e-4
    trades, pos = [], None
    zz = z.reindex(df.index.union(x.index)).loc[f"{Y0}-01-01":f"{Y1}-12-31"]
    dates = list(zz.index)
    i = 0
    while i < len(dates):
        d = dates[i]; zi = zz.iloc[i]
        if pos is None and np.isfinite(zi) and abs(zi) >= 1.5:
            pos = (d, -np.sign(zi), level.loc[d], i)
        elif pos is not None:
            d0, side, p0, i0 = pos
            if (np.sign(zi) != -side and np.isfinite(zi) and np.sign(zi) != np.sign(-side) * -1) or (np.isfinite(zi) and np.sign(zi) == side) or i - i0 >= 40:
                p1 = level.loc[d]
                trades.append(dict(entry=d0, exit=d, year=d0.year, side=side, pips=side * (p1 - p0) / pip - cost_pips, days=i - i0))
                pos = None
        i += 1
    T = pd.DataFrame(trades)
    # random-entry placebo with the same number of trades and the same holding days
    pl = []
    for _ in range(1000):
        s = 0.0
        for t in T.itertuples():
            j = rng.integers(0, max(1, len(dates) - t.days - 1))
            s += rng.choice([-1, 1]) * (level.loc[dates[j + t.days]] - level.loc[dates[j]]) / pip - cost_pips
        pl.append(s / max(1, len(T)))
    dose = df.assign(az=df.z.abs(), sF=-np.sign(df.z) * df.F20 / pip)
    res.append(dict(cross=name, n=len(df), slope=m.params[1], t=m.tvalues[1], p=p, yrs_neg=sum(v_ < 0 for v_ in yr.values()), gate=sum(yr.get(y, 0) for y in sorted(yr)[-2:]),
                    trades=len(T), net=T.pips.mean() if len(T) else np.nan, win=(T.pips > 0).mean() if len(T) else np.nan, worst=T.pips.min() if len(T) else np.nan,
                    placebo95=np.percentile(pl, 95), by_year={k: round(float(v_) * 1e4, 2) for k, v_ in yr.items()},
                    trade_year=T.groupby("year").pips.sum().round(1).to_dict() if len(T) else {},
                    dose={lab: round(float(dose[(dose.az >= lo) & (dose.az < hi)].sF.mean()), 1) for lab, lo, hi in (("1-1.5", 1, 1.5), ("1.5-2", 1.5, 2), (">=2", 2, 99))}))
R = pd.DataFrame(res)
R["holm"] = multipletests(R.p, method="holm")[1]
print(f"source {SRC}, years {Y0}-{Y1}")
for r in R.itertuples():
    ok = r.holm < .05 and r.yrs_neg >= 4 and r.gate < 0
    print(f"{r.cross}: slope {r.slope*1e4:+.2f} bp of 20-day return per unit z (HAC t {r.t:+.2f}, p {r.p:.4f}, Holm {r.holm:.4f}) | negative years {r.yrs_neg}/6 {r.by_year} | last two {r.gate*1e4:+.2f} -> {'PASS' if ok else 'FAIL'}")
    print(f"   dose (20-day reversion in pips, by |z|): {r.dose}")
    print(f"   trade (|z|>=1.5, fade, exit at z=0 or 40 days, net of {CROSS[r.cross][2]} pips): {r.trades} trades, mean {r.net:+.1f} pips, win {r.win:.0%}, worst {r.worst:+.1f} | random-entry 95th pct {r.placebo95:+.1f} | by year {r.trade_year}")
