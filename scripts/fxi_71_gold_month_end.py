"""FXI-71 per reports/PREREG_FXI_71_GOLD_MONTH_END.md. FX_YEARS=2006-2014 or 2015-2025."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import holidays, numpy as np, pandas as pd
from scipy import stats
from engine.gold_corpus import load_gold
from engine.movements import detector as D
Y0, Y1 = os.environ.get("FX_YEARS", "2006-2014").split("-")
b = load_gold(f"{int(Y0)-1}-11-01", f"{Y1}-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < pd.Timestamp(f"{int(Y1)+1}-01-01", tz="UTC")
v = D.prepare(b); v = v[v.valid]
c = v.groupby("fxday").tail(1).set_index("fxday").mid; c.index = pd.to_datetime(c.index)
us = holidays.US(years=range(int(Y0) - 1, int(Y1) + 2))
ME, CT = [], []
prev_last = None
for m in pd.period_range(f"{int(Y0)-1}-12", f"{Y1}-12", freq="M"):
    bd = [d for d in pd.date_range(m.start_time, m.end_time, freq="B") if d.date() not in us]
    lv = lambda d: c.asof(d)
    if m.year >= int(Y0) and prev_last is not None:
        me = np.log(lv(bd[-1]) / lv(bd[-4])) * 100
        mtd = np.log(lv(bd[-4]) / lv(prev_last)) * 100
        ME.append(dict(y=m.year, r=me, mtd=mtd))
        for k in range(0, len(bd) - 6, 3):
            start = prev_last if k == 0 else bd[k - 1]
            CT.append(dict(y=m.year, r=np.log(lv(bd[k + 2]) / lv(start)) * 100))
    prev_last = bd[-1]
M, C = pd.DataFrame(ME).dropna(), pd.DataFrame(CT).dropna()
p = stats.ttest_ind(M.r, C.r, equal_var=False).pvalue
sgn = np.sign(M.r.mean() - C.r.mean())
yd = M.groupby("y").r.mean() - C.groupby("y").r.mean()
same = (np.sign(yd) == sgn).sum()
disc = Y0 == "2006"
ok = p < (.05 if disc else .10) and same >= 7
print(f"years {Y0}-{Y1}: month-end 3-day gold {M.r.mean():+.3f}% (n {len(M)}) vs other 3-day blocks {C.r.mean():+.3f}% (n {len(C)}) | two-sided p {p:.4f} | same sign {same}/{len(yd)} years -> {'PASS' if ok else 'FAIL'}")
print(f"rebalancing check: corr(month-to-date gold return, month-end window) {M[['mtd','r']].corr().iloc[0,1]:+.3f}")
