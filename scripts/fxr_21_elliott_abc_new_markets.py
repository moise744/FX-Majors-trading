"""FXR-21 per reports/PREREG_FXR_21_ELLIOTT_ABC_NEW_MARKETS.md. detect_abc/sim2/htf_trend imported unchanged from fxr_20."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from fxr_20_elliott_abc import detect_abc, sim2, htf_trend
from engine.corpus import load_range
from engine.gold_corpus import load_gold, load_metal
from engine.movements import detector as D


def prep(inst, lo, hi):
    if inst == "XAUUSD": b = load_gold(lo, hi)
    elif inst == "XAGUSD": b = load_metal("XAGUSD", lo, hi)
    else: b = load_range(inst, lo, hi)
    b = b[~b.index.duplicated()].sort_index(); assert b.index.max() < pd.Timestamp(hi, tz="UTC") + pd.Timedelta(days=1)
    v = D.prepare(b); v = v[v.valid].copy(); v["sp"] = v.spread.fillna(v.spread.rolling(1440, min_periods=1).median())
    m = pd.DataFrame({"o": v.open + v.sp / 2, "h": v.high + v.sp / 2, "l": v.low + v.sp / 2, "c": v.close + v.sp / 2, "sp": v.sp})
    ny = m.index.tz_convert("America/New_York"); key = (ny - pd.Timedelta(hours=17)).normalize().tz_localize(None)
    dq = m.c.groupby(key).last(); dq = dq[~pd.DatetimeIndex(dq.index).dayofweek.isin([4, 5])]
    dend = (pd.DatetimeIndex(dq.index) + pd.Timedelta(hours=41)).tz_localize("America/New_York", ambiguous="NaT", nonexistent="shift_forward").tz_convert("UTC")
    k = ~pd.isna(dend); dq, dend = dq[k], dend[k]
    q = m.resample("4h").agg({"o": "first", "h": "max", "l": "min", "c": "last", "sp": "first"}).dropna()
    o, h, l, c = (q[x].values.astype(np.float64) for x in "ohlc")
    tr = np.maximum(h - l, np.maximum(abs(h - np.r_[c[0], c[:-1]]), abs(l - np.r_[c[0], c[:-1]]))); atr = pd.Series(tr).rolling(14).mean().values
    comm = {"XAUUSD": 0.07, "XAGUSD": 0.035}.get(inst)
    cost = q.sp.values + comm if comm else q.sp.values + {"EURUSD": 0.61e-4}.get(inst, 0.70e-4) * o
    trend = htf_trend(pd.DatetimeIndex(q.index + pd.Timedelta("4h")), pd.Series(dq.values.astype(float)), pd.DatetimeIndex(dend))
    tick = {"XAUUSD": 0.01, "XAGUSD": 0.001, "USDJPY": 0.001}.get(inst, 0.00001)
    return o, h, l, c, atr, cost, trend, tick, q.index


def trades(o, h, l, c, atr, trend, ln):
    sg, st = detect_abc(h, l, c, ln); i = np.where(sg[0] != 0)[0]; s = sg[0, i].astype(float); keep = trend[i] == s
    return i[keep] + 1, s[keep], st[0, i][keep]


# ---- S3 derivation on the already-inspected FXR-20 trades (gold/EURUSD/USDJPY 2006-2014, 4h, V1, M1)
mae, mfe = [], []
for inst in ("XAUUSD", "EURUSD", "USDJPY"):
    o, h, l, c, atr, cost, trend, tick, idx = prep(inst, "2006-01-01", "2014-12-31")
    for ln in (4, 8, 16):
        e, s, _ = trades(o, h, l, c, atr, trend, ln)
        for ee, ss in zip(e, s):
            if ee >= len(o) - 1 or not np.isfinite(atr[ee - 1]): continue
            x = min(ee + 50, len(o) - 1); ent = o[ee]; a = atr[ee - 1]
            fav = (h[ee:x + 1].max() - ent) if ss > 0 else (ent - l[ee:x + 1].min()); adv = (ent - l[ee:x + 1].min()) if ss > 0 else (h[ee:x + 1].max() - ent)
            mae.append(adv / a); mfe.append(fav / a)
K_STOP, K_TGT = float(np.percentile(mae, 80)), float(np.median(mfe))
print(f"S3 frozen from {len(mae)} inspected trades: stop = {K_STOP:.2f} ATR (80th pct adverse), target = {K_TGT:.2f} ATR (median favourable)", flush=True)


def sim3(o, h, l, c, atr, cost, e_idx, side):
    out = np.full(len(e_idx), np.nan)
    for m, (e, s) in enumerate(zip(e_idx, side)):
        if e >= len(o) - 1 or not np.isfinite(atr[e - 1]): continue
        ent = o[e]; Dd = K_STOP * atr[e - 1]; stop = ent - s * Dd; tgt = ent + s * K_TGT * atr[e - 1]; x = min(e + 50, len(o) - 1); r = None
        for j in range(e, x + 1):
            if (s > 0 and l[j] <= stop) or (s < 0 and h[j] >= stop): r = -Dd; break
            if (s > 0 and h[j] >= tgt) or (s < 0 and l[j] <= tgt): r = K_TGT * atr[e - 1]; break
        if r is None: r = s * (c[x] - ent)
        out[m] = (r - cost[e]) / Dd
    return out


rows = []
for inst, lo, hi in [(p, "2015-01-01", "2020-12-31") for p in ("GBPUSD", "AUDUSD", "USDCAD", "USDCHF", "NZDUSD")] + [("XAGUSD", "2006-01-01", "2014-12-31")]:
    o, h, l, c, atr, cost, trend, tick, idx = prep(inst, lo, hi)
    for ln in (4, 8, 16):
        e, s, stp = trades(o, h, l, c, atr, trend, ln)
        r1 = sim2(o, h, l, c, atr, cost, e, s, stp, "S1", tick); r3 = sim3(o, h, l, c, atr, cost, e, s)
        for a, b_, sd in zip(r1, r3, s): rows.append(dict(inst=inst, len=ln, side=sd, S1=a, S3=b_))
    print(inst, lo[:4], "-", hi[:4], "trades so far", sum(1 for r in rows if r["inst"] == inst), flush=True)
T = pd.DataFrame(rows)
res = []
for ex in ("S1", "S3"):
    x = T.dropna(subset=[ex]); p = stats.ttest_1samp(x[ex], 0, alternative="greater").pvalue; res.append(p)
    per = x.groupby("inst")[ex].agg(["mean", "size"]).round(3)
    print(f"\n{'PRIMARY' if ex == 'S1' else 'SECONDARY'} {ex}: trades {len(x)}, mean R {x[ex].mean():+.3f} (p {p:.4f}), win {(x[ex] > 0).mean():.0%}, long {x[x.side > 0][ex].mean():+.3f} / short {x[x.side < 0][ex].mean():+.3f}, markets positive {(per['mean'] > 0).sum()}/6")
    print("   per market:", per.to_dict("index")); print("   per length:", x.groupby("len")[ex].mean().round(3).to_dict())
hol = multipletests(res, method="holm")[1]
xs = T.dropna(subset=["S1"]); ok = xs.S1.mean() > 0 and hol[0] < .05 and (xs.groupby("inst").S1.mean() > 0).sum() >= 4
print(f"\nHolm: S1 {hol[0]:.4f}, S3 {hol[1]:.4f} -> PRIMARY {'PASS' if ok else 'FAIL'}")
T.to_csv(ROOT / "reports/phase4/FXR_21_trades.csv", index=False)
