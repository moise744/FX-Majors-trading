"""FXENG-9 (built from FXENG-7 data prep)
FXENG-7 per reports/PREREG_FXENG_7_SILVER_SIGNAL_EXITS.md."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from engine.gld_premium import premium_series, zscore
from engine.info.rawstore import last_entry, read
from engine.gold_corpus import load_metal
from engine.movements import detector as D
from engine.trend_pyramid import simulate

z = zscore(premium_series(read(last_entry("SRC-73", "gld_historical_archive.xlsx")["path"])))
b = load_metal("xagusd", "2005-09-01", "2025-12-31"); b = b[~b.index.duplicated()]; v = D.prepare(b); v = v[v.valid].copy()
v["spread"] = v.spread.fillna(v.spread.rolling(1440, min_periods=1).median())
v["mh"] = v.high + v.spread / 2; v["ml"] = v.low + v.spread / 2
g = v.groupby("fxday")
x = pd.DataFrame({"o": g.mid.first(), "h": g.mh.max(), "l": g.ml.min(), "c": g.mid.last(), "sp": g.spread.last()}); x.index = pd.to_datetime(x.index)
x["h"] = x[["h", "o", "c"]].max(axis=1); x["l"] = x[["l", "o", "c"]].min(axis=1)
pc = x.c.shift(1); tr = pd.concat([x.h - x.l, (x.h - pc).abs(), (x.l - pc).abs()], axis=1).max(axis=1)
x["N"] = tr.rolling(20, min_periods=20).mean(); x["hs"] = x.sp / 2 / x.c
ff = pd.read_csv(ROOT / "data/fred_fx/DFF.csv", parse_dates=["observation_date"]).set_index("observation_date").iloc[:, 0]
ff = pd.to_numeric(ff, errors="coerce").ffill()
gap = x.index.to_series().diff().dt.days.fillna(1).values
fr = ff.reindex(x.index, method="ffill").values / 100
cl = -(fr + 0.025) / 365 * gap; cs = -0.025 / 365 * gap
# signal: archive day d -> entry at the close of the next FX day after d
zs = z.dropna()
sig = pd.Series(0.0, index=x.index)
for d, val in zs.items():
    if abs(val) > 1.5:
        j = x.index.searchsorted(d, side="right")
        if j < len(x):
            sig.iloc[j] = np.sign(val)



def run(y0, y1):
    w = np.asarray((x.index >= f"{y0}-01-01") & (x.index <= f"{y1}-12-31"))
    xs = x[w]; s = sig[w].values; o_, h_, l_, c_, hs_, N_ = (xs[k].values for k in ("o", "h", "l", "c", "hs", "N"))
    clw, csw = cl[w], cs[w]; idx = xs.index; rows = []; k = 0
    while k < len(s) - 5:
        if s[k] == 0 or not np.isfinite(N_[k]):
            k += 1; continue
        side = s[k]; e = c_[k]; dist = 3 * N_[k]; stop = e - side * dist
        exit_px, ex_i, hit = None, k + 5, False
        for j in range(k + 1, k + 6):
            if side > 0 and l_[j] <= stop:
                exit_px, ex_i, hit = min(stop, o_[j]), j, True; break
            if side < 0 and h_[j] >= stop:
                exit_px, ex_i, hit = max(stop, o_[j]), j, True; break
        if exit_px is None:
            exit_px = c_[k + 5]
        fin = (clw[k + 1:ex_i + 1] if side > 0 else csw[k + 1:ex_i + 1]).sum()
        gross = side * np.log(exit_px / e)
        net_log = gross - hs_[k] - hs_[ex_i] - 1e-4 + fin
        h5 = side * np.log(c_[k + 5] / e) - hs_[k] - hs_[k + 5] - 1e-4 + (clw[k + 1:k + 6] if side > 0 else csw[k + 1:k + 6]).sum()
        R_unit = dist / e
        oz = 15.0 / dist
        rows.append(dict(d=idx[k], R=net_log / R_unit, R_h5=h5 / R_unit, hit=hit, usd=net_log * e * oz, oz=oz))
        k += 5
    return pd.DataFrame(rows).set_index("d")


for lab, (a, b) in (("2006-14", (2006, 2014)), ("2015-25", (2015, 2025))):
    T = run(a, b)
    eq = T.usd.cumsum()
    yrs = b - a + 1
    print(f"{lab}: n {len(T)}, safety-stop mean {T.R.mean():+.3f} R vs H5 {T.R_h5.mean():+.3f} R | stop hit {T.hit.mean():.0%} | win {(T.R>0).mean():.0%} | best {T.R.max():+.2f} worst {T.R.min():+.2f} R")
    print(f"      at $15 risk: median size {T.oz.median():.1f} oz; ${T.usd.sum():+.0f} total, ${T.usd.sum()/yrs:+.0f}/yr, max DD ${(eq-eq.cummax()).min():+.0f}; by year {T.usd.groupby(T.index.year).sum().round(0).to_dict()}")
