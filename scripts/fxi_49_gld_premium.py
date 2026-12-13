"""FXI-49 per reports/PREREG_FXI_49_GLD_PREMIUM.md (2015-2020; reads data/flows/gld_premium_2015_2020.csv). Built from the FXI-48 script."""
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

END = pd.Timestamp("2021-01-01", tz="UTC")
G = pd.read_csv(ROOT / "data/flows/gld_premium_2015_2020.csv", parse_dates=["Date"]).dropna().set_index("Date").prem
assert G.index.max() <= pd.Timestamp("2020-12-31")
z = (G - G.rolling(60, min_periods=40).mean().shift(1)) / G.rolling(60, min_periods=40).std().shift(1)
b = load_gold("2015-01-01", "2020-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < END
v = D.prepare(b); v = v[v.valid]; mid, sp = v.mid, v.spread; idx = mid.index


def at(d, hh=9, mm=30):
    t = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hh, minute=mm, tz="America/New_York").tz_convert("UTC")
    j = idx.searchsorted(t, side="right") - 1
    return (mid.iloc[j], sp.iloc[j]) if j >= 0 and t - idx[j] <= pd.Timedelta(minutes=15) else (np.nan, np.nan)


days = list(G.index)
rows = []
for k in range(1, len(days) - 6):
    d, d1, d2, d6 = days[k], days[k + 1], days[k + 2], days[k + 6]
    p0, _ = at(d); p1, s1 = at(d1); p2, s2 = at(d2); p6, _ = at(d6)
    pc, _ = at(d, 16, 0); pp, _ = at(days[k - 1], 16, 0)
    if not np.isfinite([p0, p1, p2, p6]).all():
        continue
    rows.append(dict(d=d, year=d.year, z=z.iloc[k], R1=np.log(p2 / p1) * 1e4, R5=np.log(p6 / p1) * 1e4, prior=np.log(p1 / p0) * 1e4,
                     same=np.log(pc / pp) * 1e4 if np.isfinite([pc, pp]).all() else np.nan, cost=(s1 / 2 + s2 / 2 + 0.07) / p1 * 1e4))
X = pd.DataFrame(rows).dropna(subset=["z"]).set_index("d")


def reg(y, lags):
    m = sm.OLS(X[y].values, sm.add_constant(X[["z", "prior"]].values)).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return m.params[1], m.params[1] / m.bse[1]


b1, t1 = reg("R1", 5); b5, t5 = reg("R5", 10)
p1, p5 = float(norm.sf(t1)), float(norm.sf(t5))
h = multipletests([p1, p5], method="holm")[1]
print(f"days {len(X)}")
for nm, bb, tt, pp, hh, lag in (("T1 next 24h", b1, t1, p1, h[0], 5), ("T2 next 5 days", b5, t5, p5, h[1], 10)):
    y = "R1" if lag == 5 else "R5"
    yr = {yy: sm.OLS(g[y].values, sm.add_constant(g[["z", "prior"]].values)).fit().params[1] for yy, g in X.groupby("year")}
    pos = sum(v > 0 for v in yr.values()); gate = yr[2019] + yr[2020] > 0
    print(f"{nm}: coef {bb:+.3f} bp per z (t {tt:+.2f}) p {pp:.4f} Holm {hh:.4f} | by year {{{', '.join(f'{k}: {v:+.2f}' for k, v in yr.items())}}} pos {pos}/6 gate {gate} -> {'PASS' if hh < .05 and pos >= 4 and gate else 'FAIL'}")
print(f"descriptive: same-day corr(premium z, gold return day d) {X[['z','same']].dropna().corr().iloc[0,1]:+.3f}")
big = X[X.z.abs() > 1.5]; tr = np.sign(big.z) * big.R1 - big.cost
print(f"dose |z|>1.5 (n {len(big)}): signed next-24h {(np.sign(big.z)*big.R1).mean():+.2f} bp; trade net {tr.mean():+.2f} bp (win {(tr>0).mean():.0%})")

