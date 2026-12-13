"""FXI-92 per reports/PREREG_FXI_92_OIL_TREND_STOP_GRID.md."""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
ROOT = Path(__file__).resolve().parents[1]
CHECK = os.environ.get("FXI92_CHECK")
p = pd.to_numeric(pd.read_csv(ROOT / "data/fred_fx/DCOILWTICO.csv", parse_dates=["observation_date"]).set_index("observation_date").iloc[:, 0], errors="coerce").dropna()
N20 = p.diff().abs().rolling(20, min_periods=20).mean()
rng = np.random.default_rng(2026112902); COST, FIN = 0.06, 0.025 / 365


def run(sig, k, lo, hi):
    c, N, idx = p.values, N20.values, p.index
    w = np.where((idx >= lo) & (idx <= hi))[0]; i, end = w[0], w[-1]; out = []
    while i < end:
        s = sig[i]
        if s == 0 or not np.isfinite(N[i]) or N[i] <= 0: i += 1; continue
        e = c[i]; dist = k * N[i]; stop = e - s * dist; best = e; j = i + 1; x = None
        while j <= end:
            if (s > 0 and c[j] <= stop) or (s < 0 and c[j] >= stop): x = c[j]; break
            best = max(best, c[j]) if s > 0 else min(best, c[j]); stop = max(stop, best - dist) if s > 0 else min(stop, best + dist); j += 1
        if x is None: j = end; x = c[end]
        net = s * (x - e) - COST - FIN * abs(e) * (idx[j] - idx[i]).days
        out.append((idx[i], net / dist)); i = j
    return pd.DataFrame(out, columns=["d", "R"]).set_index("d")


def cell(L, k, lo, hi):
    sig = np.sign(p.diff(L)).fillna(0).values; cand = sig != 0
    T = run(sig, k, lo, hi)
    ctl = [run(np.where(cand, rng.choice([-1.0, 1.0], len(sig)), 0), k, lo, hi).R.mean() for _ in range(200)]
    lng = run(np.where(cand, 1.0, 0), k, lo, hi).R.mean()
    return T, np.percentile(ctl, 95), lng


def rep(T, yrs):
    r_ = (T.R <= 0).astype(int); lr = r_.groupby((r_ == 0).cumsum()).sum().max()
    return (f"n {len(T)} ({len(T)/yrs:.0f}/yr), mean {T.R.mean():+.3f} R, win {(T.R>0).mean():.0%}, avg win {T.R[T.R>0].mean():+.2f}, "
            f"avg loss {T.R[T.R<0].mean():+.2f}, best {T.R.max():+.1f}, losing run {lr}, $/yr at $15 {T.R.sum()*15/yrs:+.0f}")


if CHECK:
    L, k = map(int, CHECK.split(",")); T, r95, lng = cell(L, k, "2006-01-01", "2025-12-31")
    pp = stats.ttest_1samp(T.R, 0, alternative="greater").pvalue
    print(f"CHECK 2006-25 L{L} k{k}: {rep(T, 20)} | p {pp:.4f}, random 95th {r95:+.3f}, always-long {lng:+.3f} -> {'PASS' if T.R.mean()>0 and pp<.10 and T.R.mean()>lng else 'FAIL'}")
    print("   by year:", T.R.groupby(T.index.year).mean().round(2).to_dict()); sys.exit()
rows = {}
for L in (21, 63, 252):
    for k in (2, 3, 4):
        T, r95, lng = cell(L, k, "1987-01-01", "2005-12-31")
        pp = stats.ttest_1samp(T.R, 0, alternative="greater").pvalue; rows[(L, k)] = (T, r95, lng, pp)
        print(f"L{L:3d} k{k}: {rep(T, 19)} | p {pp:.4f}, random 95th {r95:+.3f}, always-long {lng:+.3f}")
best = None
for (L, k), (T, *_ ) in rows.items():
    nbs = [kk for kk in (k - 1, k + 1) if (L, kk) in rows]
    if all(rows[(L, kk)][0].R.mean() > 0 for kk in nbs) and (best is None or T.R.mean() > rows[best][0].R.mean()): best = (L, k)
if best is None: print("no neighbour-gated cell -> FAIL"); sys.exit()
T, r95, lng, pp = rows[best]; yrs = (T.R.groupby(T.index.year).mean() > 0).sum()
ok = pp < .05 / 3 and T.R.mean() > r95 and T.R.mean() > lng and yrs >= 11
print(f"\nselected L{best[0]} k{best[1]}: mean {T.R.mean():+.3f} R, p {pp:.4f} (bar {.05/3:.4f}), random 95th {r95:+.3f}, always-long {lng:+.3f}, years+ {yrs}/19 -> {'DISCOVERY PASS' if ok else 'FAIL'}")
print("   by year:", T.R.groupby(T.index.year).mean().round(2).to_dict())
