"""FXI-64 per reports/PREREG_FXI_64_GOLD_AUTUMN_EFFECT.md. FX_YEARS=2003-2014 (discovery) or 2015-2025 (held-out one-shot)."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from engine.gold_corpus import load_gold
from engine.movements import detector as D

Y0, Y1 = os.environ.get("FX_YEARS", "2003-2014").split("-")
b = load_gold(f"{int(Y0)-1}-12-01", f"{Y1}-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < pd.Timestamp(f"{int(Y1)+1}-01-01", tz="UTC")
v = D.prepare(b); v = v[v.valid]
last = v.groupby("fxday").tail(1).set_index("fxday"); last.index = pd.to_datetime(last.index)
me = last.groupby(last.index.to_period("M")).tail(1)
me.index = me.index.to_period("M")
r = np.log(me.mid).diff().dropna() * 100
r = r[(r.index >= pd.Period(f"{Y0}-01", "M")) & (r.index <= pd.Period(f"{Y1}-12", "M"))]
X = pd.DataFrame({"r": r, "m": r.index.month, "y": r.index.year})
aut = X.m.isin([9, 11])
p = stats.ttest_ind(X[aut].r, X[~aut].r, equal_var=False, alternative="greater").pvalue
yd = X[aut].groupby("y").r.mean() - X[~aut].groupby("y").r.mean()
disc = Y0 == "2003"
need = 7 if disc else 6
ok = (p < (.05 if disc else .10)) and X[aut].r.mean() > 0 and (yd > 0).sum() >= need
print(f"years {Y0}-{Y1}, months {len(X)}: Sep+Nov {X[aut].r.mean():+.2f}%/month (n {aut.sum()}) vs others {X[~aut].r.mean():+.2f}% | one-sided p {p:.4f} | Sep+Nov > others in {(yd>0).sum()}/{len(yd)} years -> {'PASS' if ok else 'FAIL'}")
print("mean by calendar month (%):", X.groupby("m").r.mean().round(2).to_dict())
sp = me.spread.reindex(r.index) / me.mid.reindex(r.index) * 100
cost = (sp.fillna(sp.median()) + 0.07 / me.mid.reindex(r.index) * 100 + 4.0 / 12)
tr = (X.r - cost)[aut]
print(f"trade long gold in Sep and Nov only: net {tr.mean():+.2f}%/month held, {tr.groupby(X[aut].y).sum().round(1).to_dict()} per year; buy-and-hold all months {X.r.mean():+.2f}%/month")
