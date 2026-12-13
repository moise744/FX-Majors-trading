"""FXI-16 per reports/PREREG_FXI_16_POLICY_CYCLE.md. Discovery 2015-2020 ONLY (asserted). FX_PRICE_SOURCE=ecb for the reproduction."""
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
from engine.movements import detector as D

SRC = os.environ.get("FX_PRICE_SOURCE", "dukascopy")
CC = ["EUR", "JPY", "GBP", "CHF", "CAD", "AUD", "NZD"]
PAIR = {"EUR": ("EURUSD", 1), "GBP": ("GBPUSD", 1), "AUD": ("AUDUSD", 1), "NZD": ("NZDUSD", 1), "JPY": ("USDJPY", -1), "CHF": ("USDCHF", -1), "CAD": ("USDCAD", -1)}
R = pd.read_csv(ROOT / "data/macro_fundamental/policy_rates_v6.csv", parse_dates=["date"]).set_index("date")
Rm = R.resample("ME").last(); Rm.index = Rm.index.to_period("M")

V, H = {}, {}
for c, (pair, s) in PAIR.items():
    b = load_range(pair, "2015-01-01", "2020-12-31"); b = b[~b.index.duplicated()]
    assert b.index.max() < pd.Timestamp("2021-01-01", tz="UTC")
    v = D.prepare(b); v = v[v.valid]
    last = v.groupby("fxday").tail(1).set_index("fxday")
    me = last.groupby(last.index.to_period("M")).tail(1); me.index = me.index.to_period("M")
    V[c] = s * np.log(me.mid); H[c] = (me.spread / me.mid) / 2
V = pd.DataFrame(V); H = pd.DataFrame(H)
if SRC == "ecb":
    E = pd.read_csv(ROOT / "data/macro_fundamental/ecb_fx_daily.csv", parse_dates=["Unnamed: 0"]).set_index("Unnamed: 0").sort_index().loc["2015-01-01":"2020-12-31"]
    Em = E.groupby(E.index.to_period("M")).tail(1); Em.index = Em.index.to_period("M")
    V = pd.DataFrame({"EUR": np.log(Em.USD), **{c: np.log(Em.USD / Em[c]) for c in ["GBP", "JPY", "CHF", "CAD", "AUD", "NZD"]}})[CC]

d6 = Rm[CC].sub(Rm.USD, axis=0) - (Rm[CC].sub(Rm.USD, axis=0)).shift(6)
P = np.sign(d6.round(4)).reindex(V.index)[CC]
T = np.sign(V - V.shift(3))[CC]
months = [m for m in V.index if m >= pd.Period("2015-07", "M") and m - 1 in V.index]
ret = (V - V.shift(1)) + (Rm[CC].sub(Rm.USD, axis=0) / 100 / 12).shift(1).reindex(V.index)   # income at the prior month's differential


def book(pos):
    """pos: DataFrame of positions decided at m-1 (index m-1), applied to returns of month m. Returns net monthly series."""
    out, prev = [], pd.Series(0.0, index=CC)
    for m in months:
        w = pos.loc[m - 1].fillna(0) / 7.0
        r = ret.loc[m].fillna(0)
        cost = float(((w - prev).abs() * H.loc[m - 1].fillna(0)).sum()) * 2 + 0.01 / 12 * float(w.abs().sum())
        out.append(dict(m=m, net=float((w * r).sum()) - cost, active=float((w != 0).mean())))
        prev = w
    return pd.DataFrame(out).set_index("m")


B1 = book(P)
Bf = book(T.where((T == P) & (P != 0), 0))
Bu = book(T)
Ba = book(T.where((T == -P) & (P != 0), 0))


def hac_p(x):
    m = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
    t = m.params[0] / m.bse[0]
    from scipy.stats import norm
    return float(norm.sf(t))


p1 = hac_p(B1.net)
diff = Bf.net - Bu.net
p2 = max(hac_p(diff), hac_p(Bf.net))
h = multipletests([p1, p2], method="holm")[1]
yr = lambda s: s.groupby(s.index.year).sum()


def gate(s):
    y = yr(s)
    return int((y > 0).sum()), float(y.get(2019, 0) + y.get(2020, 0))


pos1, g1 = gate(B1.net); posd, gd = gate(diff)
print(f"source {SRC}; months {len(months)}; policy signal active {B1.active.mean():.0%} of currency-months")
print(f"T1 policy-cycle portfolio: {B1.net.mean()*12*100:+.2f}%/yr net, Sharpe {B1.net.mean()/B1.net.std()*np.sqrt(12):+.2f} | p {p1:.4f} Holm {h[0]:.4f} | years + {pos1}/6 {(yr(B1.net)*100).round(2).to_dict()} | 2019+2020 {g1*100:+.2f}%")
print(f"T2 trend filtered by the cycle: {Bf.net.mean()*12*100:+.2f}%/yr vs unfiltered {Bu.net.mean()*12*100:+.2f}%/yr vs against-the-cycle {Ba.net.mean()*12*100:+.2f}%/yr | "
      f"filtered-unfiltered {diff.mean()*12*100:+.2f}%/yr | p {p2:.4f} Holm {h[1]:.4f} | years + {posd}/6 {(yr(diff)*100).round(2).to_dict()} | 2019+2020 {gd*100:+.2f}%")
ok1 = h[0] < .05 and pos1 >= 4 and g1 >= 0
ok2 = h[1] < .05 and posd >= 4 and gd >= 0 and Bf.net.mean() > 0
print("T1:", "PASS" if ok1 else ("DECAY-FLAGGED" if h[0] < .05 and pos1 >= 4 else "FAIL"), "| T2:", "PASS" if ok2 else ("DECAY-FLAGGED" if h[1] < .05 and posd >= 4 and Bf.net.mean() > 0 else "FAIL"))
for name, Bx in (("policy", B1), ("filtered trend", Bf), ("unfiltered trend", Bu)):
    eq = 500 * (1 + Bx.net).cumprod()
    print(f"   {name:16s}: worst month {Bx.net.min()*100:+.2f}%, max drawdown {((eq/eq.cummax())-1).min()*100:+.1f}%, $500 -> ${eq.iloc[-1]:,.0f}")
pd.concat({"policy": B1.net, "filtered": Bf.net, "unfiltered": Bu.net, "against": Ba.net}, axis=1).to_csv(ROOT / f"reports/phase4/FXI_16_monthly_{SRC}.csv")
