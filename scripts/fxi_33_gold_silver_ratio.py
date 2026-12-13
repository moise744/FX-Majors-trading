"""FXI-33 per reports/PREREG_FXI_33_GOLD_SILVER_RATIO.md. Discovery 2015-2020 only (asserted); FX_YEARS=2021-2023 for a
V1 one-shot only if discovery passes. Daily mids at the 17:00 NY FX-day close (detector.prepare validity)."""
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

from engine.gold_corpus import load_gold, load_metal
from engine.movements import detector as D

Y0, Y1 = os.environ.get("FX_YEARS", "2015-2020").split("-")
V1 = Y0 != "2015"
LOAD0 = "2015-01-01" if not V1 else f"{int(Y0) - 1}-01-01"
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
COMM = {"g": 0.07, "s": 0.035}   # $ per oz round trip (prereg)
rng = np.random.default_rng(20261133)


def daily(b):
    b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b); v = v[v.valid]
    t = v.groupby("fxday").tail(1).set_index("fxday")
    t.index = pd.to_datetime(t.index)
    return t[["mid", "spread"]]


G = daily(load_gold(LOAD0, f"{Y1}-12-31")); S = daily(load_metal("xagusd", LOAD0, f"{Y1}-12-31"))
X = pd.concat({"g": G.mid, "s": S.mid, "gs": G.spread, "ss": S.spread}, axis=1).dropna()
print(f"years {Y0}-{Y1}; common days {len(X)}; ratio median {(X.g / X.s).median():.1f}")


def build(x):
    z = (x - x.rolling(120, min_periods=120).mean()) / x.rolling(120, min_periods=120).std()
    f = x.shift(-20) - x
    d = pd.DataFrame({"z": z, "f": f}).loc[f"{Y0}-01-01":f"{Y1}-12-31"].dropna()
    return d


def slope(d):
    m = sm.OLS(d.f.values, sm.add_constant(d.z.values)).fit(cov_type="HAC", cov_kwds={"maxlags": 20})
    return float(m.params[1]), float(m.bse[1])


lr, lg, ls = np.log(X.g / X.s), np.log(X.g), np.log(X.s)
Dr, Dg, Ds = build(lr), build(lg), build(ls)
b, se = slope(Dr); p1 = float(norm.cdf(b / se))
bg, bs = slope(Dg)[0], slope(Ds)[0]
dstat = b - (bg + bs) / 2
J = pd.concat({"r": Dr, "g": Dg, "s": Ds}, axis=1).dropna()
blocks = [J.iloc[i:i + 20] for i in range(0, len(J), 20)]
def sl(z, f):
    zc = z - z.mean(); return float((zc * (f - f.mean())).sum() / (zc ** 2).sum())
boot = []
for _ in range(1000):
    k = pd.concat([blocks[j] for j in rng.integers(0, len(blocks), len(blocks))])
    boot.append(sl(k["r"].z, k["r"].f) - (sl(k["g"].z, k["g"].f) + sl(k["s"].z, k["s"].f)) / 2)
p2 = float(np.mean(np.array(boot) >= 0))
h = multipletests([p1, p2], method="holm")[1]
yr = {y: slope(g)[0] for y, g in Dr.groupby(Dr.index.year) if len(g) > 60}
neg = sum(v < 0 for v in yr.values())
ys = sorted(yr); gate = (yr[ys[-1]] + yr[ys[-2]]) < 0
need = 2 if V1 else 4
ok = h[0] < .05 and h[1] < .05 and neg >= need and (gate or V1)
print(f"T1 ratio slope {b:+.4f} (se {se:.4f}) p {p1:.4f} Holm {h[0]:.4f}")
print(f"T2 specificity: ratio {b:+.4f} vs gold {bg:+.4f}, silver {bs:+.4f} -> diff {dstat:+.4f}, boot p {p2:.4f} Holm {h[1]:.4f}")
print(f"slope by year {{{', '.join(f'{y}: {v:+.4f}' for y, v in yr.items())}}} -> negative {neg}/{len(yr)}; decay gate (last two < 0) {gate}")
print(f"RESULT: {'PASS' if ok else 'FAIL'}")
# dose: forward 20-day ratio move in the reversion direction, by |z|
Dr["rev"] = -np.sign(Dr.z) * Dr.f * 1e4
print("dose (mean 20-day reversion, bp) |z| <1 / 1-1.5 / 1.5-2 / >=2:",
      [round(Dr[(Dr.z.abs() >= a) & (Dr.z.abs() < c)].rev.mean(), 1) for a, c in ((0, 1), (1, 1.5), (1.5, 2), (2, 99))])

# trade (reported): pair trade on the ratio, entry at the close when |z| >= 1.5, exit at z crossing 0 or 40 days
zf = ((lr - lr.rolling(120, min_periods=120).mean()) / lr.rolling(120, min_periods=120).std()).loc[f"{Y0}-01-01":f"{Y1}-12-31"]
days = zf.index; T = []; i = 0
while i < len(days) - 1:
    z0 = zf.iloc[i]
    if np.isnan(z0) or abs(z0) < 1.5:
        i += 1; continue
    pos = -np.sign(z0); j = i + 1
    while j < len(days) - 1 and j - i < 40 and np.sign(zf.iloc[j]) == np.sign(z0):
        j += 1
    d0, d1 = days[i], days[j]
    gross = pos * (lr.loc[d1] - lr.loc[d0])
    cost = sum((X.loc[d, "gs"] / 2 + COMM["g"] / 2) / X.loc[d, "g"] + (X.loc[d, "ss"] / 2 + COMM["s"] / 2) / X.loc[d, "s"] for d in (d0, d1))
    T.append(dict(entry=d0, exit=d1, days=j - i, pos=pos, gross=gross * 1e4, net=(gross - cost) * 1e4))
    i = j + 1
T = pd.DataFrame(T)
if len(T):
    print(f"trade: {len(T)} trades, mean net {T.net.mean():+.1f} bp (gross {T.gross.mean():+.1f}), win {(T.net > 0).mean():.0%}, median hold {T.days.median():.0f} d, "
          f"total {T.net.sum():+.0f} bp; by year {T.groupby(T.entry.dt.year).net.sum().round(0).to_dict()}")
    plac = []
    pos_days = np.arange(len(days) - 41)
    for _ in range(1000):
        e = rng.choice(pos_days, len(T)); hd = rng.choice(T.days.values, len(T)); sg = rng.choice([-1, 1], len(T))
        plac.append(np.mean([sg[k] * (lr.loc[days[e[k] + hd[k]]] - lr.loc[days[e[k]]]) * 1e4 for k in range(len(T))]))
    print(f"random-entry placebo (gross): 95th pct {np.percentile(plac, 95):+.1f} bp vs actual gross {T.gross.mean():+.1f}")
    T.to_csv(ROOT / f"reports/phase4/FXI_33_trades_{Y0}_{Y1}.csv", index=False)
