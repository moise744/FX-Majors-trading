"""FXI-63 per reports/PREREG_FXI_63_JAPAN_PRE_HOLIDAY_MORNING.md. FX_YEARS=2015-2020 (or 2021-2023 / 2024-2025 one-shots later); FX_PRICE_SOURCE=fxcm."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from engine.corpus import load_range
if os.environ.get("FX_PRICE_SOURCE") == "fxcm":
    from engine.second_source import load_fxcm as load_range
from engine.gotobi import gotobi_days, tokyo_business
from engine.movements import detector as D

Y0, Y1 = os.environ.get("FX_YEARS", "2015-2020").split("-")
b = load_range("USDJPY", f"{Y0}-01-01", f"{Y1}-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < pd.Timestamp(f"{int(Y1)+1}-01-01", tz="UTC")
v = D.prepare(b); v = v[v.valid]; idx = v.index
got, jp = gotobi_days(f"{Y0}-01-01", f"{int(Y1)}-12-31"); got = {g.date() for g in got}


def at(d, hh, mm):
    t = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hh, minute=mm, tz="Asia/Tokyo").tz_convert("UTC")
    j = idx.searchsorted(t, side="left")
    return v.iloc[j] if j < len(idx) and idx[j] - t <= pd.Timedelta(minutes=20) else None


def is_pre(d):
    n = d + pd.Timedelta(days=1)
    while not tokyo_business(n, jp):
        n += pd.Timedelta(days=1)
    gap = (n - d).days
    return gap > (3 if d.dayofweek == 4 else 1)


rows = []
for d in pd.date_range(f"{Y0}-01-01", f"{Y1}-12-31", freq="B"):
    if not tokyo_business(d, jp):
        continue
    a, z = at(d, 7, 0), at(d, 9, 55)
    if a is None or z is None:
        continue
    pre, g = is_pre(d), d.date() in got
    grp = "PREG" if pre and g else ("PRE" if pre else ("GOTO" if g else "ORD"))
    net = ((z.close) - (a.close + a.spread)) / (a.close + a.spread) * 1e4 - 0.70   # buy at ask 07:00, sell at bid 09:55
    rows.append(dict(d=d, year=d.year, g=grp, r=np.log(z.mid / a.mid) * 1e4, net=net))
X = pd.DataFrame(rows)
P, O = X[X.g == "PRE"], X[X.g == "ORD"]
p = stats.ttest_ind(P.r, O.r, equal_var=False, alternative="greater").pvalue
yd = P.groupby("year").r.mean() - O.groupby("year").r.mean()
disc = Y0 == "2015"
ok = p < .05 and (yd > 0).sum() >= (4 if disc else max(1, len(yd) - 1 if len(yd) == 3 else len(yd))) and (not disc or yd.iloc[-2:].sum() > 0)
print(f"source {os.environ.get('FX_PRICE_SOURCE','dukascopy')}, years {Y0}-{Y1}: PRE {P.r.mean():+.2f} bp (n {len(P)}) vs ORD {O.r.mean():+.2f} (n {len(O)}) | PRE+GOTO {X[X.g=='PREG'].r.mean():+.2f} (n {(X.g=='PREG').sum()}) | GOTO {X[X.g=='GOTO'].r.mean():+.2f}")
print(f"T1 PRE > ORD: p {p:.4f} | diff by year {yd.round(2).to_dict()} -> {'PASS' if ok else 'FAIL'} | long trade at real ask/bid + commission on PRE: {P.net.mean():+.2f} bp (win {(P.net>0).mean():.0%})")
