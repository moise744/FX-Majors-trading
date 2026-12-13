"""FXI-30 per reports/PREREG_FXI_30_CALM_MEAN_REVERSION.md. FX_YEARS=2015-2020 (discovery) or 2021-2023 (V1); FX_PRICE_SOURCE=fxcm."""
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

from engine.corpus import load_range
from engine.movements import detector as D

SRC = os.environ.get("FX_PRICE_SOURCE", "dukascopy")
if SRC == "fxcm":
    from engine.second_source import load_fxcm as load_range
Y0, Y1 = os.environ.get("FX_YEARS", "2015-2020").split("-")
V1 = Y0 != "2015"
LOAD0 = "2015-01-01" if not V1 else f"{int(Y0) - 2}-01-01"   # warm-up (discovery-period prices as baseline only)
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
COST = {"EURUSD": .7, "USDJPY": 1.0, "GBPUSD": 1.0, "USDCHF": 1.2, "USDCAD": 1.2, "AUDUSD": 1.2, "NZDUSD": 1.5}
rng = np.random.default_rng(20261138)
res = {}
for p, c in COST.items():
    b = load_range(p, LOAD0, f"{Y1}-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b); v = v[v.valid]
    x = np.log(v.groupby("fxday").tail(1).set_index("fxday").mid); x.index = pd.to_datetime(x.index)
    r = x.diff(); rv = r.rolling(60, min_periods=60).std()
    calm = rv < rv.rolling(252, min_periods=200).median().shift(1)
    known = rv.rolling(252, min_periods=200).median().shift(1).notna()
    z = (x - x.rolling(120, min_periods=120).mean()) / x.rolling(120, min_periods=120).std()
    mr = (-np.sign(z)).where(z.abs() >= 1, 0.0).where(known)
    nxt = x.shift(-1) - x
    def run(pos):
        return (pos * nxt - c / 1e4 * pos.diff().abs()).loc[f"{Y0}-01-01":f"{Y1}-12-31"].dropna()
    pc = mr.where(calm, 0.0).where(known); pt = mr.where(~calm, 0.0).where(known)
    res[p] = dict(C=run(pc), T=run(pt), A=run(mr), actC=(pc != 0).loc[f"{Y0}":f"{Y1}"].mean(), actT=(pt != 0).loc[f"{Y0}":f"{Y1}"].mean(),
                  calm=float(calm.where(known).loc[f"{Y0}":f"{Y1}"].mean()))
P = {k: pd.concat({n: res[n][k] for n in res}, axis=1).mean(axis=1).dropna() for k in ("C", "T", "A")}
aC = np.mean([res[n]["actC"] for n in res]); aT = np.mean([res[n]["actT"] for n in res])


def hac_p(s):
    m = sm.OLS(s.values, np.ones(len(s))).fit(cov_type="HAC", cov_kwds={"maxlags": 20})
    return float(norm.sf(m.params[0] / m.bse[0]))


p1 = hac_p(P["C"])
J = pd.DataFrame({"C": (P["C"] / aC), "T": (P["T"] / aT)}).dropna()
blocks = [J.iloc[i:i + 20] for i in range(0, len(J), 20)]
diffs = []
for _ in range(2000):
    s = pd.concat([blocks[j] for j in rng.integers(0, len(blocks), len(blocks))])
    diffs.append(float(s["C"].to_numpy().mean() - s["T"].to_numpy().mean()))
p2 = float(np.mean(np.array(diffs) <= 0))
h = multipletests([p1, p2], method="holm")[1]
yC = P["C"].groupby(P["C"].index.year).sum() * 1e4
yD = (J["C"] - J["T"]).groupby(J.index.year).mean() * 1e4 * 252
gate = (yC.iloc[-2:].sum() > 0) and (yD.iloc[-2:].sum() > 0)
need = 2 if V1 else 4
ok = h[0] < .05 and h[1] < .05 and (yC > 0).sum() >= need and (yD > 0).sum() >= need and (gate or V1)
ann = lambda s: s.mean() * 252 * 1e4
print(f"source {SRC}, years {Y0}-{Y1}; calm share {np.mean([res[n]['calm'] for n in res]):.2f}; active share C {aC:.2f}, T {aT:.2f}")
for k in ("C", "T", "A"):
    eq = P[k].cumsum()
    print(f"  {k}: {ann(P[k]):+.1f} bp/yr, Sharpe {P[k].mean()/P[k].std()*np.sqrt(252):+.2f}, max DD {((eq-eq.cummax()).min())*1e4:+.0f} bp, by year {(P[k].groupby(P[k].index.year).sum()*1e4).round(0).to_dict()}")
print(f"  per active day: C {J['C'].mean()*252*1e4:+.1f} vs T {J['T'].mean()*252*1e4:+.1f} bp/yr-equivalent")
print(f"T1 C > 0: p {p1:.4f} Holm {h[0]:.4f} | T2 C > T (per active day): p {p2:.4f} Holm {h[1]:.4f} | C years + {int((yC>0).sum())}/{len(yC)}, C-T years + {int((yD>0).sum())}/{len(yD)} | gate {gate} -> {'PASS' if ok else 'FAIL'}")
print("per pair C (bp/yr):", {n: round(ann(res[n]['C']), 0) for n in res}, "| T:", {n: round(ann(res[n]['T']), 0) for n in res})
