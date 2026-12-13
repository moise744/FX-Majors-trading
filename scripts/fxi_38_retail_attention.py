"""FXI-38 per reports/PREREG_FXI_38_RETAIL_ATTENTION_WIKIPEDIA.md (2015-07 → 2020 discovery; reads views <= 2020 only)."""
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
from engine.gold_corpus import load_gold
from engine.movements import detector as D
from engine.movements.ccy_index import PAIR_OF, ccy_index

END = pd.Timestamp("2021-01-01", tz="UTC")
CCY = {"USD": "United_States_dollar", "EUR": "Euro", "JPY": "Japanese_yen", "GBP": "Pound_sterling", "CHF": "Swiss_franc",
       "CAD": "Canadian_dollar", "AUD": "Australian_dollar", "NZD": "New_Zealand_dollar"}
V = pd.read_csv(ROOT / "data/attention/wiki_pageviews.csv", dtype={"day": str}); V["day"] = pd.to_datetime(V.day)
V = V[V.day <= "2020-12-31"]; P = V.pivot(index="day", columns="article", values="views")
P["GOLD"] = P.Gold_as_an_investment + P.Gold
L = np.log(P)
A = (L - L.rolling(60, min_periods=40).mean().shift(1)) / L.rolling(60, min_periods=40).std().shift(1)


def closes(b):
    b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b); v = v[v.valid]
    t = v.groupby("fxday").tail(1).set_index("fxday"); t.index = pd.to_datetime(t.index)
    return t


g = closes(load_gold("2015-01-01", "2020-12-31"))
lm = {p: np.log(closes(load_range(p, "2015-01-01", "2020-12-31")).mid) for p in sorted({v[0] for v in PAIR_OF.values()})}
LM = pd.DataFrame(lm).dropna()
IDX = pd.DataFrame({c: ccy_index(LM, c) for c in CCY})
days = LM.index.intersection(g.index)


def known(sig):
    # FX day t (closing 17:00 NY of calendar date t) may use page-view days <= t-1 (UTC day t-1 complete by 00:00 UTC t; published hours later)
    s = sig.copy(); s.index = s.index + pd.Timedelta(days=1)
    return s.reindex(days, method="ffill", limit=3)


def hac(y, X, lags):
    m = sm.OLS(y, sm.add_constant(X)).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return m.params, m.bse


lg = np.log(g.mid.reindex(days))
f5, p5 = lg.shift(-5) - lg, lg - lg.shift(5)
Ag = known(A.GOLD)
d1 = pd.DataFrame({"f": f5, "a": Ag, "p": p5}).loc["2015-09-01":"2020-12-31"].dropna()
pr, se = hac(d1.f.values, d1[["a", "p"]].values, 10)
z1 = pr[1] / se[1]; P1 = float(norm.cdf(z1))
yr1 = {y: hac(x.f.values, x[["a", "p"]].values, 10)[0][1] for y, x in d1.groupby(d1.index.year)}

AC = pd.DataFrame({c: known(A[a]) for c, a in CCY.items()})
RA = AC.sub(AC.mean(axis=1), axis=0)
F5 = IDX.reindex(days).shift(-5) - IDX.reindex(days)
st = pd.concat({"s": RA.stack(), "r": F5.stack()}, axis=1).dropna()
st = st[st.index.get_level_values(0) >= "2015-09-01"]
IC = st.groupby(level=0).apply(lambda x: x.s.rank().corr(x.r.rank()) if len(x) >= 6 else np.nan).dropna()
m = sm.OLS(IC.values, np.ones(len(IC))).fit(cov_type="HAC", cov_kwds={"maxlags": 10}); z2 = m.params[0] / m.bse[0]; P2 = float(norm.cdf(z2))
yr2 = IC.groupby(IC.index.year).mean().to_dict()
h = multipletests([P1, P2], method="holm")[1]
for name, b, zz, p, hh, yr in (("H1 gold", pr[1], z1, P1, h[0], yr1), ("H2 currencies", IC.mean(), z2, P2, h[1], yr2)):
    neg = sum(v < 0 for v in yr.values()); gate = (yr.get(2019, 0) + yr.get(2020, 0)) < 0
    ok = hh < .05 and neg >= 4 and gate
    print(f"{name}: coef/IC {b:+.5f} (z {zz:+.2f}) p {p:.4f} Holm {hh:.4f} | by year {{{', '.join(f'{k}: {v:+.4f}' for k, v in yr.items())}}} neg {neg}/{len(yr)} gate {gate} -> {'PASS' if ok else 'FAIL'}")
# reported
hi = d1[d1.a > 2]
print(f"gold dose: A>2 days n {len(hi)}, mean next-5-day {hi.f.mean()*1e4:+.1f} bp vs other {d1[d1.a <= 2].f.mean()*1e4:+.1f} bp")
sp = g.spread.reindex(days)
tr = []
for t in hi.index:
    i = days.get_loc(t)
    if i + 5 < len(days):
        e, x = days[i], days[i + 5]
        tr.append((-(lg[x] - lg[e]) - (sp[e] / 2 + sp[x] / 2 + 0.07) / g.mid[e]) * 1e4)
print(f"gold short 5 days when A>2: n {len(tr)}, mean net {np.mean(tr):+.1f} bp, win {np.mean(np.array(tr) > 0):.0%}" if tr else "no trades")
clean = d1[(d1.a.abs() <= 6)]
pc, sc = hac(clean.f.values, clean[["a", "p"]].values, 10)
print(f"descriptive, excluding |A| > 6 spike days: gold coef {pc[1]:+.5f} (z {pc[1]/sc[1]:+.2f})")
print("per-currency 5-day rank corr:", {c: round(pd.concat([RA[c], F5[c]], axis=1).dropna().corr(method='spearman').iloc[0, 1], 4) for c in CCY})
ag = np.log(g.mid.reindex(days)).diff().abs()
print(f"positive control: same-day corr(gold attention, |gold return| of the viewed day) {pd.concat([A.GOLD, ag.rename('r').set_axis(ag.index)], axis=1).dropna().corr(method='spearman').iloc[0,1]:+.3f}")
