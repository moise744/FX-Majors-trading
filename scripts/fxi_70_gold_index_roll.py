"""FXI-70 per reports/PREREG_FXI_70_GOLD_INDEX_ROLL.md. FX_YEARS=2006-2014 or 2015-2025."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import holidays, numpy as np, pandas as pd
from scipy import stats
from engine.gold_corpus import load_gold
from engine.movements import detector as D
Y0, Y1 = os.environ.get("FX_YEARS", "2006-2014").split("-")
b = load_gold(f"{int(Y0)-1}-12-01", f"{Y1}-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < pd.Timestamp(f"{int(Y1)+1}-01-01", tz="UTC")
v = D.prepare(b); v = v[v.valid]
c = v.groupby("fxday").tail(1).set_index("fxday").mid; c.index = pd.to_datetime(c.index)
us = holidays.US(years=range(int(Y0) - 1, int(Y1) + 2))
rows = []
for m in pd.period_range(f"{Y0}-01", f"{Y1}-12", freq="M"):
    bd = [d for d in pd.date_range(m.start_time, m.end_time, freq="B") if d.date() not in us]
    if len(bd) < 15:
        continue
    def lv(d):
        return c.asof(d) if d >= c.index[0] else np.nan
    r = np.log(lv(bd[8]) / lv(bd[3])) * 100; rec = np.log(lv(bd[13]) / lv(bd[8])) * 100
    rows.append(dict(y=m.year, mo=m.month, roll=m.month in (1, 3, 5, 7, 11), r=r, rec=rec))
X = pd.DataFrame(rows).dropna()
R, O = X[X.roll], X[~X.roll]
p = stats.ttest_ind(R.r, O.r, equal_var=False, alternative="less").pvalue
yd = R.groupby("y").r.mean() - O.groupby("y").r.mean()
disc = Y0 == "2006"; need = 6
ok = p < (.05 if disc else .10) and (yd < 0).sum() >= need
print(f"years {Y0}-{Y1}: roll window (bd5-9) ROLL {R.r.mean():+.2f}% (n {len(R)}) vs OTHER {O.r.mean():+.2f}% (n {len(O)}) | one-sided p {p:.4f} | ROLL<OTHER years {(yd<0).sum()}/{len(yd)} -> {'PASS' if ok else 'FAIL'}")
print(f"mechanism check, recovery bd10-14: ROLL {R.rec.mean():+.2f}% vs OTHER {O.rec.mean():+.2f}%")
