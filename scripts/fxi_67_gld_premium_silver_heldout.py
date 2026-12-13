"""FXI-67 per reports/PREREG_FXI_67_GLD_PREMIUM_TO_SILVER.md (GLD premium -> SILVER, HELD-OUT one-shot 2015-2025)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import norm

from engine.gold_corpus import load_metal
from engine.movements import detector as D

END = pd.Timestamp("2026-01-01", tz="UTC")
G = pd.read_csv(ROOT / "data/flows/gld_premium_2014_09_2025.csv", parse_dates=["Date"]).set_index("Date").prem
z = (G - G.rolling(60, min_periods=40).mean().shift(1)) / G.rolling(60, min_periods=40).std().shift(1)
b = load_metal("xagusd", "2014-09-01", "2025-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < END
v = D.prepare(b); v = v[v.valid]; mid, sp = v.mid, v.spread; idx = mid.index


def at(d):
    t = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=9, minute=30, tz="America/New_York").tz_convert("UTC")
    j = idx.searchsorted(t, side="right") - 1
    return (mid.iloc[j], sp.iloc[j]) if j >= 0 and t - idx[j] <= pd.Timedelta(minutes=15) else (np.nan, np.nan)


days = list(G.index); rows = []
for k in range(1, len(days) - 6):
    d = days[k]
    if d < pd.Timestamp("2015-01-01"):
        continue
    (p0, _), (p1, s1), (p6, s6) = at(d), at(days[k + 1]), at(days[k + 6])
    if np.isfinite([p0, p1, p6]).all() and np.isfinite(z.iloc[k]):
        rows.append(dict(d=d, year=d.year, z=z.iloc[k], R5=np.log(p6 / p1) * 1e4, prior=np.log(p1 / p0) * 1e4, cost=(s1 / 2 + s6 / 2 + 0.07) / p1 * 1e4))
X = pd.DataFrame(rows).set_index("d")
m = sm.OLS(X.R5.values, sm.add_constant(X[["z", "prior"]].values)).fit(cov_type="HAC", cov_kwds={"maxlags": 10})
t = m.params[1] / m.bse[1]; p = float(norm.sf(t))
yr = {y: sm.OLS(g.R5.values, sm.add_constant(g[["z", "prior"]].values)).fit().params[1] for y, g in X.groupby("year")}
ok = p < .10 and sum(v > 0 for v in yr.values()) >= 6
print(f"HELD-OUT 2015-2025 SILVER days {len(X)}: coef {m.params[1]:+.2f} bp per z (t {t:+.2f}) one-sided p {p:.4f} | by year {{{', '.join(f'{k}: {v:+.2f}' for k, v in yr.items())}}} -> {'PASS' if ok else 'FAIL'}")
tr, last = [], None
for dd, r in X[X.z.abs() > 1.5].iterrows():
    if last is not None and (dd - last).days < 7:
        continue
    last = dd; tr.append(np.sign(r.z) * r.R5 - r.cost)
print(f"5-day trade |z|>1.5 non-overlapping: n {len(tr)}, net {np.mean(tr):+.2f} bp, win {np.mean(np.array(tr)>0):.0%}")
