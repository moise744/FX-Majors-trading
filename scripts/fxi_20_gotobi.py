"""FXI-20 per reports/PREREG_FXI_20_GOTOBI.md. Discovery 2015-2020 ONLY (asserted). FX_PRICE_SOURCE=fxcm for the reproduction."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from engine.corpus import load_range
from engine.gotobi import gotobi_days, tokyo_business
from engine.movements import detector as D

SRC = os.environ.get("FX_PRICE_SOURCE", "dukascopy")
if SRC == "fxcm":
    from engine.second_source import load_fxcm as load_range
Y0, Y1 = os.environ.get("FX_YEARS", "2015-2020").split("-")
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
TK = "Asia/Tokyo"
G, jp = gotobi_days(f"{Y0}-01-01", f"{Y1}-12-31")
G = set(G)
b = load_range("USDJPY", f"{Y0}-01-01", f"{Y1}-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < END
v = D.prepare(b)
full = pd.date_range(v.index.min(), v.index.max(), freq="1min")
lm = np.log(v.mid.where(v.valid)).reindex(full).ffill(limit=4)
bid = v.close.where(v.valid).reindex(full).ffill(limit=4)
ask = (v.close + v.spread).where(v.valid).reindex(full).ffill(limit=4)
ts = lambda d, hm: pd.Timestamp(f"{d:%Y-%m-%d} {hm}").tz_localize(TK).tz_convert("UTC")
rows = []
for d in pd.bdate_range(f"{Y0}-01-01", f"{Y1}-12-31"):
    if not tokyo_business(d, jp):
        continue
    t7, t955, t11 = ts(d, "07:00"), ts(d, "09:55"), ts(d, "11:00")
    # implementation fix (disclosed, rule unchanged in intent): 07:00 JST = 22:00 UTC falls in the rollover exclusion
    # in winter, so the start point is the first valid minute at or after 07:00 within 20 minutes
    w = lm.loc[t7:t7 + pd.Timedelta(minutes=20)].dropna()
    t7 = w.index[0] if len(w) else t7
    a = lm.get(t955, np.nan) - lm.get(t7, np.nan); bb = lm.get(t11, np.nan) - lm.get(t955, np.nan)
    pips = (bid.get(t955, np.nan) - ask.get(t7, np.nan)) / 0.01
    last = (d + pd.offsets.MonthEnd(0)).normalize()
    big = d in G and (d.day >= 25 or (last - d).days <= 3)
    rows.append(dict(d=d, year=d.year, gotobi=d in G, big=big, a=a, b=bb, pips=pips))
X = pd.DataFrame(rows).dropna(subset=["a", "b"])
g, o = X[X.gotobi], X[~X.gotobi]
p1 = max(stats.ttest_ind(g.a, o.a, equal_var=False, alternative="greater").pvalue, stats.ttest_1samp(g.a, 0, alternative="greater").pvalue)
p2 = stats.ttest_ind(g.b, o.b, equal_var=False, alternative="less").pvalue
h = multipletests([p1, p2], method="holm")[1]
d1 = (g.groupby("year").a.mean() - o.groupby("year").a.mean()) * 1e4
d2 = (g.groupby("year").b.mean() - o.groupby("year").b.mean()) * 1e4
gate1 = d1.iloc[-2:].sum(); gate2 = d2.iloc[-2:].sum()
ok1 = h[0] < .05 and (d1 > 0).sum() >= 4 and gate1 > 0
ok2 = h[1] < .05 and (d2 < 0).sum() >= 4 and gate2 < 0
print(f"source {SRC}, years {Y0}-{Y1}: gotobi days {len(g)}, other Tokyo business days {len(o)}")
print(f"T1 pre-fix 07:00->09:55 JST: gotobi {g.a.mean()*1e4:+.2f} bp vs other {o.a.mean()*1e4:+.2f} bp | p {p1:.4f} Holm {h[0]:.4f} | yearly diff {d1.round(2).to_dict()} | last two {gate1:+.2f} -> {'PASS' if ok1 else 'FAIL'}")
print(f"T2 post-fix 09:55->11:00 JST: gotobi {g.b.mean()*1e4:+.2f} bp vs other {o.b.mean()*1e4:+.2f} bp | p {p2:.4f} Holm {h[1]:.4f} | yearly diff {d2.round(2).to_dict()} | last two {gate2:+.2f} -> {'PASS' if ok2 else 'FAIL'}")
print(f"dose: month-end/25th gotobi pre-fix {X[X.big].a.mean()*1e4:+.2f} bp (n {int(X.big.sum())}) vs other gotobi {g[~g.big].a.mean()*1e4:+.2f} bp")
print(f"trade buy USDJPY 07:00 ask -> 09:55 bid: gotobi {g.pips.mean():+.2f} pips (win {(g.pips > 0).mean():.0%}), other days {o.pips.mean():+.2f} pips | gotobi by year {g.groupby('year').pips.mean().round(2).to_dict()}")
X.to_csv(ROOT / f"reports/phase4/FXI_20_cases_{SRC}_{Y0}_{Y1}.csv", index=False)
