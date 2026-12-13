"""FXI-37 per reports/PREREG_FXI_37_NEWS_MOOD_REVERSAL_V1.md: one-shot V1 2021-2023. Signal construction copied verbatim from
scripts/fxi_36_news_mood_next_day.py (only the years change); 2020 GDELT and prices are warm-up only."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
import statsmodels.api as sm
from scipy.stats import norm
from statsmodels.stats.multitest import multipletests
from engine.corpus import load_range
from engine.movements import detector as D
from engine.movements.ccy_index import PAIR_OF, ccy_index

REG = {"US": "USD", "EA": "EUR", "UK": "GBP", "JP": "JPY", "CH": "CHF", "CA": "CAD", "AU": "AUD", "NZ": "NZD"}
END = pd.Timestamp("2024-01-01", tz="UTC")
G = pd.concat([pd.read_parquet(ROOT / f"data/gdelt/agg_{y}.parquet") for y in range(2020, 2024)])
G = G[G.region.isin(REG)].copy(); assert G.first_known.max() < END + pd.Timedelta(hours=1)
G["fxday"] = pd.to_datetime(D.fx_day(pd.DatetimeIndex(G.first_known)).values)
G["tw"] = G.tone_mean * G.n_events
a = G.groupby(["fxday", "region"]).agg(n=("n_events", "sum"), tw=("tw", "sum")); a["tone"] = a.tw / a.n
a.loc[a.n < 20, "tone"] = np.nan; tone = a.tone.unstack().rename(columns=REG)
lm = {}
for p in sorted({v[0] for v in PAIR_OF.values()}):
    b = load_range(p, "2020-01-01", "2023-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b); v = v[v.valid]; last = v.groupby("fxday").tail(1).set_index("fxday"); lm[p] = np.log(last.mid)
LM = pd.DataFrame(lm); LM.index = pd.to_datetime(LM.index); LM = LM.dropna()
IDX = pd.DataFrame({c: ccy_index(LM, c) for c in REG.values()}); ret = IDX.diff(); nxt = ret.shift(-1)


def sig(t):
    z = (t - t.rolling(20, min_periods=15).mean().shift(1)) / t.rolling(60, min_periods=40).std().shift(1)
    z = z.where(z.notna().sum(axis=1) >= 6); return z.sub(z.mean(axis=1), axis=0)


def ic_series(s, r):
    d = pd.concat({"s": s.stack(), "r": r.stack()}, axis=1).dropna()
    return d.groupby(level=0).apply(lambda g: g.s.rank().corr(g.r.rank()) if len(g) >= 6 else np.nan).dropna()


def nw_t(x, lags):
    m = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags}); return float(m.params[0] / m.bse[0])


S = sig(tone).reindex(IDX.index)
W0 = slice("2021-01-01", "2023-12-29")
IC = ic_series(S, nxt).loc[W0]; t1 = nw_t(IC, 5); p1 = float(norm.cdf(t1))            # T1: IC < 0
rk = S.rank(axis=1); nv = S.notna().sum(axis=1)
Wd = ((rk <= 2).astype(float) - (rk > nv.values[:, None] - 2).astype(float)) / 2        # reversed: long the 2 lowest S, short the 2 highest
Wd = Wd.where(nv >= 6, 0.0).fillna(0.0)
H = Wd.rolling(5, min_periods=1).mean()                                                  # 5 overlapping sleeves
net5 = ((H * nxt).sum(axis=1) - H.diff().abs().sum(axis=1) * 1.5e-4).loc[W0]
net5 = net5[H.loc[net5.index].abs().sum(axis=1) > 0]; t2 = nw_t(net5, 10); p2 = float(norm.sf(t2))
h = multipletests([p1, p2], method="holm")[1]; yr = IC.groupby(IC.index.year).mean()
ok = h[0] <= .01 and h[1] < .05 and (yr < 0).sum() >= 2
print(f"V1 days with signal {len(IC)}; mean IC {IC.mean():+.4f} (t {t1:+.2f}), one-sided p {p1:.4f}, Holm {h[0]:.4f}")
print(f"IC by year {yr.round(4).to_dict()} -> negative {(yr < 0).sum()}/3")
print(f"T2 5-day reversed long-short: net {net5.mean()*1e4*252:+.1f} bp/yr (t {t2:+.2f}), p {p2:.4f}, Holm {h[1]:.4f}; by year {(net5.groupby(net5.index.year).sum()*1e4).round(0).to_dict()} bp")
print(f"RESULT: {'PASS' if ok else 'FAIL'}")
d1 = ((Wd * nxt).sum(axis=1) - Wd.diff().abs().sum(axis=1) * 1.5e-4).loc[W0]; d1 = d1[Wd.loc[d1.index].abs().sum(axis=1) > 0]
print(f"reported: daily reversed long-short net {d1.mean()*1e4*252:+.1f} bp/yr (turnover {Wd.diff().abs().sum(axis=1).loc[d1.index].mean():.2f}/day)")
pc = {c: round(pd.concat([S[c], nxt[c]], axis=1).loc[W0].dropna().rank().corr().iloc[0, 1], 4) for c in REG.values()}
print("per-currency next-day rank corr:", pc)
ICc = ic_series(S, ret).loc[W0]; print(f"positive control, same-day tone vs same-day return: mean IC {ICc.mean():+.4f} (t {nw_t(ICc, 5):+.2f})")
