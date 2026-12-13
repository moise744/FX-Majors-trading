"""FXI-36 per reports/PREREG_FXI_36_NEWS_MOOD_NEXT_DAY.md (GDELT 2015-2020 discovery)."""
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
from engine.movements.ccy_index import PAIR_OF, ccy_index

REG = {"US": "USD", "EA": "EUR", "UK": "GBP", "JP": "JPY", "CH": "CHF", "CA": "CAD", "AU": "AUD", "NZ": "NZD"}
END = pd.Timestamp("2021-01-01", tz="UTC")

# tone per FX day
G = pd.concat([pd.read_parquet(ROOT / f"data/gdelt/agg_{y}.parquet") for y in range(2015, 2021)])
G = G[G.region.isin(REG)].copy()
assert G.first_known.max() < END + pd.Timedelta(hours=1)
G["fxday"] = pd.to_datetime(D.fx_day(pd.DatetimeIndex(G.first_known)).values)
G["tw"] = G.tone_mean * G.n_events; G["gw"] = G.goldstein_mean * G.n_events
a = G.groupby(["fxday", "region"]).agg(n=("n_events", "sum"), tw=("tw", "sum"), gw=("gw", "sum"))
a["tone"] = a.tw / a.n; a["gold"] = a.gw / a.n
a.loc[a.n < 20, ["tone", "gold"]] = np.nan
tone = a.tone.unstack().rename(columns=REG); gold = a.gold.unstack().rename(columns=REG)

# currency index daily returns
lm = {}
for p in sorted({v[0] for v in PAIR_OF.values()}):
    b = load_range(p, "2015-01-01", "2020-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b); v = v[v.valid]
    last = v.groupby("fxday").tail(1).set_index("fxday")
    lm[p] = np.log(last.mid)
LM = pd.DataFrame(lm); LM.index = pd.to_datetime(LM.index); LM = LM.dropna()
IDX = pd.DataFrame({c: ccy_index(LM, c) for c in REG.values()})
ret = IDX.diff()            # close d-1 -> d
nxt = ret.shift(-1)          # close d -> d+1


def sig(t):
    z = (t - t.rolling(20, min_periods=15).mean().shift(1)) / t.rolling(60, min_periods=40).std().shift(1)
    z = z.where(z.notna().sum(axis=1) >= 6)
    return z.sub(z.mean(axis=1), axis=0)


S = sig(tone).reindex(IDX.index)
SG = sig(gold).reindex(IDX.index)


def ic_series(s, r):
    d = pd.concat({"s": s.stack(), "r": r.stack()}, axis=1).dropna()
    return d.groupby(level=0).apply(lambda g: g.s.rank().corr(g.r.rank()) if len(g) >= 6 else np.nan).dropna()


def nw_p(x, lags=5, alt="greater"):
    m = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    t = m.params[0] / m.bse[0]
    return float(norm.sf(t)), float(t)


IC = ic_series(S, nxt)
p1, t1 = nw_p(IC)
# long-short 2x2
rk = S.rank(axis=1)
nv = S.notna().sum(axis=1)
W = ((rk > nv.values[:, None] - 2).astype(float) - (rk <= 2).astype(float)) / 2
W = W.where(nv >= 6, 0.0).fillna(0.0)
gross = (W * nxt).sum(axis=1)
turn = W.diff().abs().sum(axis=1)
net = (gross - turn * 1.5e-4).loc["2015-03-01":"2020-12-30"]
net = net[W.loc[net.index].abs().sum(axis=1) > 0]
p2, t2 = nw_p(net)
h = multipletests([p1, p2], method="holm")[1]
yr = IC.groupby(IC.index.year).mean()
gate = yr.loc[[2019, 2020]].sum() > 0
ok = h[0] < .05 and h[1] < .05 and (yr > 0).sum() >= 4 and gate
print(f"days with signal {len(IC)}; mean IC {IC.mean():+.4f} (t {t1:+.2f}) p {p1:.4f} Holm {h[0]:.4f}")
print(f"IC by year {yr.round(4).to_dict()} -> positive {(yr>0).sum()}/6; decay gate {gate}")
print(f"long-short: gross {gross.loc[net.index].mean()*1e4*252:+.1f} bp/yr, net {net.mean()*1e4*252:+.1f} bp/yr (t {t2:+.2f}) p {p2:.4f} Holm {h[1]:.4f}; "
      f"turnover {turn.loc[net.index].mean():.2f}/day; net by year {(net.groupby(net.index.year).sum()*1e4).round(0).to_dict()}")
print(f"RESULT: {'PASS' if ok else 'FAIL'}")
pc = {}
for c in REG.values():
    d = pd.concat([S[c], nxt[c]], axis=1).dropna()
    pc[c] = round(d.iloc[:, 0].rank().corr(d.iloc[:, 1].rank()), 4)
print("per-currency next-day rank corr:", pc)
ICg = ic_series(SG, nxt); ICc = ic_series(S, ret)
print(f"Goldstein version (descriptive): mean IC {ICg.mean():+.4f} (t {nw_p(ICg)[1]:+.2f})")
print(f"positive control, same-day tone vs same-day return: mean IC {ICc.mean():+.4f} (t {nw_p(ICc)[1]:+.2f})")
