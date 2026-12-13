"""FXI-86 per reports/PREREG_FXI_88_SILVER_TSMOM_STOP_GRID.md."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from engine.gold_corpus import load_metal
from engine.movements import detector as D
from engine.trend_pyramid import simulate
rng = np.random.default_rng(2026118801)
KS = [1, 1.5, 2, 3, 4, 6]; ENT = ["TS"]; SEEDS = 200
CHECK = os.environ.get("FXI86_CHECK")          # "k,entry" only after a discovery pass
b = load_metal("xagusd", "2006-01-01", "2025-12-31"); b = b[~b.index.duplicated()]; v = D.prepare(b); v = v[v.valid].copy()
v["spread"] = v.spread.fillna(v.spread.rolling(1440, min_periods=1).median()); v["mh"] = v.high + v.spread / 2; v["ml"] = v.low + v.spread / 2
g = v.groupby("fxday")
x = pd.DataFrame({"o": g.mid.first(), "h": g.mh.max(), "l": g.ml.min(), "c": g.mid.last(), "sp": g.spread.last()}); x.index = pd.to_datetime(x.index)
x["h"] = x[["h", "o", "c"]].max(axis=1); x["l"] = x[["l", "o", "c"]].min(axis=1)
pc = x.c.shift(1); tr = pd.concat([x.h - x.l, (x.h - pc).abs(), (x.l - pc).abs()], axis=1).max(axis=1)
x["N"] = tr.rolling(20, min_periods=20).mean(); x["hs"] = x.sp / 2 / x.c
ff = pd.to_numeric(pd.read_csv(ROOT / "data/fred_fx/DFF.csv", parse_dates=["observation_date"]).set_index("observation_date").iloc[:, 0], errors="coerce").ffill()
gap = x.index.to_series().diff().dt.days.fillna(1).values
fr = ff.reindex(x.index, method="ffill").values / 100
cl = -(fr + 0.025) / 365 * gap; cs = -0.025 / 365 * gap; comm = 1e-4
c, h, l = x.c, x.h, x.l
S = {}
for k, n in (("B20", 20), ("B55", 55)):
    hi, lo = h.shift(1).rolling(n, min_periods=n).max(), l.shift(1).rolling(n, min_periods=n).min()
    S[k] = pd.Series(np.where(c > hi, 1, np.where(c < lo, -1, 0)), index=c.index)
S["TS"] = np.sign(c / c.shift(252) - 1).fillna(0)


def go(y0, y1, e, k_, d_override=None):
    w = np.asarray((x.index >= f"{y0}-01-01") & (x.index <= f"{y1}-12-31"))
    a = [x[q].values[w].astype(float) for q in ("o", "h", "l", "c", "hs", "N")]
    d = S[e].values[w].astype(float) if d_override is None else d_override
    t = simulate(*a, d, cl[w], cs[w], comm, k_, k_, 1.0, 1, False)
    T = pd.DataFrame(t, columns=["i0", "i1", "units", "R", "gross", "side"])
    T["year"] = x.index[w][T.i1.astype(int)].year; T["oz"] = 15 / (k_ * a[5][T.i0.astype(int)])
    return T, d, w


def cell(y0, y1, e, k_):
    T, d, w = go(y0, y1, e, k_)
    mask = d != 0
    coin = [go(y0, y1, e, k_, np.where(mask, rng.choice([-1.0, 1.0], len(d)), 0.0))[0].R.mean() for _ in range(SEEDS)]
    lng = go(y0, y1, e, k_, np.where(mask, 1.0, 0.0))[0].R.mean()
    return T, np.array(coin), lng


def report(T):
    r = (T.R <= 0).astype(int); lr = r.groupby((r == 0).cumsum()).sum().max()
    return (f"n {len(T)}, mean {T.R.mean():+.3f} R, win {(T.R>0).mean():.0%}, avg win {T.R[T.R>0].mean():+.2f}, avg loss {T.R[T.R<0].mean():+.2f}, "
            f"best {T.R.max():+.1f}, longest losing run {lr}, $/yr at $15 {T.R.sum()*15/T.year.nunique():+.0f}, median size {T.oz.median():.1f} oz")


if CHECK:
    k_, e = CHECK.split(","); k_ = float(k_)
    T, coin, lng = cell(2015, 2025, e, k_)
    p = stats.ttest_1samp(T.R, 0, alternative="greater").pvalue
    print(f"CHECK 2015-25 {e} k{k_}: {report(T)}\n  p {p:.4f}, random 95th {np.percentile(coin,95):+.3f}, always-long {lng:+.3f} -> {'PASS' if p<.10 and T.R.mean()>lng else 'FAIL'}")
    print("  by year:", T.groupby("year").R.mean().round(2).to_dict()); sys.exit()
rows, res = [], {}
for e in ENT:
    for k_ in KS:
        T, coin, lng = cell(2007, 2014, e, k_)
        res[(e, k_)] = (T, coin, lng)
        rows.append(dict(entry=e, k=k_, n=len(T), R=T.R.mean(), rand95=np.percentile(coin, 95), long=lng, win=(T.R > 0).mean(), usd_yr=T.R.sum() * 15 / 8))
G = pd.DataFrame(rows); print(G.round(3).to_string(index=False))
best = None
for e in ENT:
    for j in range(1, len(KS) - 1):
        if res[(e, KS[j - 1])][0].R.mean() > 0 and res[(e, KS[j + 1])][0].R.mean() > 0:
            if best is None or res[(e, KS[j])][0].R.mean() > res[best][0].R.mean(): best = (e, KS[j])
if best is None:
    print("no neighbour-gated cell -> FAIL"); sys.exit()
T, coin, lng = res[best]; p = stats.ttest_1samp(T.R, 0, alternative="greater").pvalue
yr = T.groupby("year").R.mean()
ok = p < .05 and T.R.mean() > np.percentile(coin, 95) and T.R.mean() > lng and (yr > 0).sum() >= 5
print(f"\nselected {best}: {report(T)}\n  p {p:.4f} (bar 0.05), random 95th {np.percentile(coin,95):+.3f}, always-long {lng:+.3f}, positive years {(yr>0).sum()}/{len(yr)} with trades -> {'DISCOVERY PASS' if ok else 'FAIL'}")
print("  by year:", yr.round(2).to_dict())
