"""FXI-29 per reports/PREREG_FXI_29_REGIME_SWITCH.md. FX_YEARS=2015-2020 (discovery) by default; FX_PRICE_SOURCE=fxcm."""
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
LOAD0 = "2015-01-01" if Y0 == "2015" else f"{int(Y0) - 1}-01-01"   # one prior year as warm-up for later one-shots
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
COST = {"EURUSD": .7, "USDJPY": 1.0, "GBPUSD": 1.0, "USDCHF": 1.2, "USDCAD": 1.2, "AUDUSD": 1.2, "NZDUSD": 1.5, "EURGBP": 1.4, "AUDNZD": 2.4}


def daily(pair):
    b = load_range(pair, LOAD0, f"{Y1}-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b); v = v[v.valid]
    L = v.groupby("fxday").tail(1).set_index("fxday").mid; L.index = pd.to_datetime(L.index)
    return np.log(L)


base = {p: daily(p) for p in ["EURUSD", "USDJPY", "GBPUSD", "USDCHF", "USDCAD", "AUDUSD", "NZDUSD"]}
base["AUDNZD"] = (base["AUDUSD"] - base["NZDUSD"]).dropna()
base["EURGBP"] = (base["EURUSD"] - base["GBPUSD"]).dropna()


def vr(x):
    r1 = x.diff()
    out = pd.Series(np.nan, index=x.index)
    vals = x.values
    for i in range(240, len(x)):
        w = vals[i - 240:i + 1]
        d1 = np.diff(w); r20 = w[20::20] - w[:-20:20][:len(w[20::20])]
        if len(r20) >= 10 and d1.var() > 0:
            out.iloc[i] = r20.var(ddof=1) / (20 * d1.var(ddof=1))
    return out


pnl = {}
regime_share = {}
for name, x in base.items():
    z = (x - x.rolling(120, min_periods=120).mean()) / x.rolling(120, min_periods=120).std()
    mr = (-np.sign(z)).where(z.abs() >= 1, 0.0)
    tr = np.sign(x - x.shift(60))
    V = vr(x)
    S_pos = mr.where(V < 1, tr); O_pos = tr.where(V < 1, mr)
    nxt = x.shift(-1) - x
    c = COST[name] / 1e4
    def run(pos):
        pos = pos.where(V.notna())
        return (pos * nxt - c * pos.diff().abs()).loc[f"{Y0}-01-01":f"{Y1}-12-31"].dropna()
    pnl[name] = {"S": run(S_pos), "O": run(O_pos), "MR": run(mr), "TR": run(tr)}
    regime_share[name] = float((V.loc[f"{Y0}":f"{Y1}"] < 1).mean())
P = {k: pd.concat({n: pnl[n][k] for n in pnl}, axis=1).mean(axis=1).dropna() for k in ("S", "O", "MR", "TR")}


def hac_p(s):
    m = sm.OLS(s.values, np.ones(len(s))).fit(cov_type="HAC", cov_kwds={"maxlags": 20})
    return float(norm.sf(m.params[0] / m.bse[0]))


p1, p2 = hac_p(P["S"]), hac_p(P["S"] - P["O"])
h = multipletests([p1, p2], method="holm")[1]
yS = P["S"].groupby(P["S"].index.year).sum() * 1e4
yD = (P["S"] - P["O"]).groupby(P["S"].index.year).sum() * 1e4
gate = yS.iloc[-2:].sum() > 0 and yD.iloc[-2:].sum() > 0
ok = h[0] < .05 and h[1] < .05 and (yS > 0).sum() >= 4 and (yD > 0).sum() >= 4 and gate
ann = lambda s: s.mean() * 252 * 1e4
sh = lambda s: s.mean() / s.std() * np.sqrt(252)
print(f"source {SRC}, years {Y0}-{Y1}; range-climate share by series {({k: round(v, 2) for k, v in regime_share.items()})}")
for k in ("S", "O", "MR", "TR"):
    eq = P[k].cumsum()
    print(f"  {k:2s}: {ann(P[k]):+.1f} bp/yr (portfolio of 9, equal weight), Sharpe {sh(P[k]):+.2f}, max DD {((eq - eq.cummax()).min())*1e4:+.0f} bp, by year {(P[k].groupby(P[k].index.year).sum()*1e4).round(0).to_dict()}")
print(f"T1 S > 0: p {p1:.4f} Holm {h[0]:.4f} | T2 S - O > 0: p {p2:.4f} Holm {h[1]:.4f} | S years + {int((yS > 0).sum())}/{len(yS)}, S-O years + {int((yD > 0).sum())}/{len(yD)} | decay gate {gate} -> {'PASS' if ok else 'FAIL'}")
print("per series S (bp/yr):", {n: round(ann(pnl[n]['S']), 0) for n in pnl}, "| S-O:", {n: round(ann(pnl[n]['S'] - pnl[n]['O']), 0) for n in pnl})
pd.concat(P, axis=1).to_csv(ROOT / f"reports/phase4/FXI_29_{SRC}_{Y0}_{Y1}.csv")
