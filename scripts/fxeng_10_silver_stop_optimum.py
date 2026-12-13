"""FXENG-10 per reports/PREREG_FXENG_10_SILVER_STOP_OPTIMUM.md. Data prep copied from FXENG-9 unchanged."""
import re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "scripts/fxeng_9_silver_safety_stop.py").read_text(encoding="utf-8")
prep = src.split("def run(")[0]
exec(prep)
import numpy as np, pandas as pd
from scipy import stats
KS = [0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0]; MODES = {"F5": (5, False), "F10": (10, False), "T20": (20, True)}


def run(y0, y1, k_, hold, trail):
    w = np.asarray((x.index >= f"{y0}-01-01") & (x.index <= f"{y1}-12-31"))
    xs = x[w]; s = sig[w].values; o_, h_, l_, c_, hs_, N_ = (xs[c].values for c in ("o", "h", "l", "c", "hs", "N"))
    clw, csw = cl[w], cs[w]; idx = xs.index; rows = []; i = 0
    while i < len(s) - hold:
        if s[i] == 0 or not np.isfinite(N_[i]):
            i += 1; continue
        side = s[i]; e = c_[i]; dist = k_ * N_[i]; stop = e - side * dist; best = e
        px, ex = None, i + hold
        for j in range(i + 1, i + hold + 1):
            if side > 0 and l_[j] <= stop: px, ex = min(stop, o_[j]), j; break
            if side < 0 and h_[j] >= stop: px, ex = max(stop, o_[j]), j; break
            if trail:
                best = max(best, c_[j]) if side > 0 else min(best, c_[j])
                stop = max(stop, best - dist) if side > 0 else min(stop, best + dist)
        if px is None: px = c_[i + hold]
        fin = (clw[i + 1:ex + 1] if side > 0 else csw[i + 1:ex + 1]).sum()
        net = side * np.log(px / e) - hs_[i] - hs_[ex] - 1e-4 + fin
        rows.append(dict(d=idx[i], R=net / (dist / e), oz=15 / dist))
        i += hold
    return pd.DataFrame(rows).set_index("d")


res = {}
for m, (hold, tr) in MODES.items():
    for k_ in KS:
        res[(k_, m)] = (run(2006, 2014, k_, hold, tr), run(2015, 2025, k_, hold, tr))
G = pd.DataFrame([dict(k=k_, mode=m, nA=len(a), A=a.R.mean(), B=b.R.mean(), winB=(b.R > 0).mean(), bestB=b.R.max(),
                       usd_yr_A=a.R.sum() * 15 / 9, usd_yr_B=b.R.sum() * 15 / 11, oz=b.oz.median()) for (k_, m), (a, b) in res.items()])
print(G.round(3).to_string(index=False))
base = res[(3.0, "F5")]; print(f"base k3 F5: A {base[0].R.mean():+.3f} (FXENG-9 +0.019), B {base[1].R.mean():+.3f} (+0.003)")
best = None
for m in MODES:
    for j in range(1, len(KS) - 1):
        if res[(KS[j - 1], m)][0].R.mean() > 0 and res[(KS[j + 1], m)][0].R.mean() > 0:
            if best is None or res[(KS[j], m)][0].R.mean() > res[best][0].R.mean(): best = (KS[j], m)
if best is None:
    print("no cell passes the neighbour gate on 2006-14 -> FAIL"); sys.exit()
a, b = res[best]; p = stats.ttest_1samp(b.R, 0, alternative="greater").pvalue
ok = p < .10 and b.R.mean() > base[1].R.mean()
run_ = (b.R <= 0).astype(int); lr = run_.groupby((run_ == 0).cumsum()).sum().max()
print(f"selected on 2006-14: k {best[0]} {best[1]} -> A {a.R.mean():+.3f} R (n {len(a)})")
print(f"check 2015-25: {b.R.mean():+.3f} R (n {len(b)}), p {p:.3f}, base {base[1].R.mean():+.3f} -> {'PASS (forward only)' if ok else 'FAIL'}")
print(f"  win {(b.R>0).mean():.0%}, best {b.R.max():+.2f}, worst {b.R.min():+.2f}, longest losing run {lr}, $/yr at $15 {b.R.sum()*15/11:+.0f}, by year {b.R.groupby(b.index.year).mean().round(2).to_dict()}")
