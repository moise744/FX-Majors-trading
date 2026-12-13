"""FXENG-7 per reports/PREREG_FXENG_7_SILVER_SIGNAL_EXITS.md."""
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
    xs = x[w]; s = sig[w].values; a = [xs[k].values.astype(float) for k in ("o", "h", "l", "c", "hs", "N")]
    out = {}
    for nm, add in (("ST", False), ("STA", True)):
        t = simulate(*a, s, cl[w], cs[w], 1e-4, 2.0, 3.0, 1.0, 4, add)
        R = pd.DataFrame(t, columns=["i0", "i1", "u", "R", "g", "side"])
        Rs = (R.R * 2 * xs.N.values[R.i0.astype(int)] / xs.c.values[R.i0.astype(int)]) * 100   # R units -> % of first-unit notional
        out[nm] = pd.Series(Rs.values, index=xs.index[R.i0.astype(int)])
    for H in (5, 10):
        res, k = [], 0
        c, hs = xs.c.values, xs.hs.values; idx = xs.index
        while k < len(s) - H:
            if s[k] != 0:
                fin = (cl[w][k + 1:k + H + 1] if s[k] > 0 else cs[w][k + 1:k + H + 1]).sum()
                res.append((idx[k], (s[k] * np.log(c[k + H] / c[k]) - hs[k] - hs[k + H] - 1e-4 + fin) * 100)); k += H
            else:
                k += 1
        out[f"H{H}"] = pd.Series(dict(res))
    return out


def stats_(sr):
    eq = (sr / 100 * 10000).cumsum()
    return dict(n=len(sr), mean=round(sr.mean(), 3), sharpe=round(sr.mean() / sr.std(), 3), win=round((sr > 0).mean(), 2), worst=round(sr.min(), 2), dd=round((eq - eq.cummax()).min(), 0))


A = run(2006, 2014); B = run(2015, 2025)
SA = {k: stats_(v) for k, v in A.items()}; SB = {k: stats_(v) for k, v in B.items()}
for k in ("H5", "H10", "ST", "STA"):
    print(f"{k:4s} 2006-14 {SA[k]} | 2015-25 {SB[k]}")
pick = max(SA, key=lambda k: SA[k]["sharpe"])
print(f"selected on 2006-2014 (highest Sharpe): {pick}")
if pick == "H5":
    print("VALIDATION: the selected exit is H5 itself -> H5 stays")
else:
    print(f"VALIDATION 2015-2025: {pick} mean {SB[pick]['mean']:+.3f}% vs H5 {SB['H5']['mean']:+.3f}% -> {'PASS' if SB[pick]['mean'] > SB['H5']['mean'] else 'FAIL (H5 stays)'}")
    print("per year 2015-25:", {k: v.groupby(v.index.year).sum().round(1).to_dict() for k, v in B.items() if k in (pick, 'H5')})
