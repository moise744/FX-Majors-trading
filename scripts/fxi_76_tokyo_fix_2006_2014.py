"""FXI-76 per reports/PREREG_FXI_76_TOKYO_FIX_2006_2014.md (FXI-20/59 constructions on USDJPY 2006-2014)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from engine.corpus import load_range
from engine.gotobi import gotobi_days
from engine.movements import detector as D

b = load_range("USDJPY", "2006-01-01", "2014-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < pd.Timestamp("2015-01-01", tz="UTC")
v = D.prepare(b); v = v[v.valid]; idx = v.index
got, jp = gotobi_days("2006-01-01", "2014-12-31"); got = {g.date() for g in got}


def at(d, hh, mm):
    t = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hh, minute=mm, tz="Asia/Tokyo").tz_convert("UTC")
    j = idx.searchsorted(t, side="left")
    return v.iloc[j] if j < len(idx) and idx[j] - t <= pd.Timedelta(minutes=20) else None


rows = []
for d in pd.date_range("2006-01-02", "2014-12-31", freq="B"):
    a, z = at(d, 7, 0), at(d, 9, 55)
    if a is None or z is None:
        continue
    g = "HOL" if d.date() in jp else ("GOTO" if d.date() in got else "ORD")
    if g == "GOTO":
        e = a.close + a.spread; net = (z.close - e) / e * 1e4 - 0.70
    elif g == "HOL":
        e = a.close; net = (e - (z.close + z.spread)) / e * 1e4 - 0.70
    else:
        net = np.nan
    rows.append(dict(d=d, year=d.year, g=g, r=np.log(z.mid / a.mid) * 1e4, net=net))
X = pd.DataFrame(rows)
G, H, O = (X[X.g == k] for k in ("GOTO", "HOL", "ORD"))
p1 = stats.ttest_ind(G.r, O.r, equal_var=False, alternative="greater").pvalue
p2 = stats.ttest_ind(H.r, O.r, equal_var=False, alternative="less").pvalue
h = multipletests([p1, p2], method="holm")[1]
y1 = G.groupby("year").r.mean() - O.groupby("year").r.mean(); y2 = H.groupby("year").r.mean() - O.groupby("year").r.mean()
print(f"2006-2014: GOTO {G.r.mean():+.2f} bp (n {len(G)}) | HOL {H.r.mean():+.2f} (n {len(H)}) | ORD {O.r.mean():+.2f} (n {len(O)})")
print(f"T1 GOTO > ORD: p {p1:.4f} Holm {h[0]:.4f} | right sign {(y1>0).sum()}/{len(y1)} years -> {'PASS' if h[0] < .05 and (y1>0).sum() >= 6 else 'FAIL'} | by year {y1.round(2).to_dict()}")
print(f"T2 HOL < ORD: p {p2:.4f} Holm {h[1]:.4f} | right sign {(y2<0).sum()}/{len(y2)} years -> {'PASS' if h[1] < .05 and (y2<0).sum() >= 6 else 'FAIL'} | by year {y2.round(2).to_dict()}")
print(f"trade at real bid/ask + commission: gotobi long {G.net.mean():+.2f} bp (win {(G.net>0).mean():.0%}), holiday short {H.net.mean():+.2f} bp (win {(H.net>0).mean():.0%}); combined calendar {pd.concat([G.net, H.net]).mean():+.2f} bp/trade, $10k position per year {(pd.concat([G, H]).groupby('year').net.sum() / 1e4 * 10000).round(0).to_dict()}")
